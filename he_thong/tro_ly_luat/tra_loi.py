"""
Trả lời câu hỏi luật giao thông của shipper (QĐ-030, QĐ-049): câu hỏi -> đoạn luật liên quan (tim_kiem.BoTim) + đoạn văn bản
sửa đổi của chúng -> câu trả lời có dẫn nguồn.

Hai chế độ:
  - 'trich'  : không gọi mô hình, không tốn phí. Trả nguyên văn vài đoạn liên quan nhất kèm trích dẫn. Dùng khi chưa có khóa API
               hoặc khi gọi mô hình lỗi.
  - 'claude' : gửi câu hỏi + các đoạn cho Claude, bắt trả lời CHỈ từ các đoạn, dẫn [số đoạn], dùng nội dung đã sửa đổi, nói rõ
               khi các đoạn không đủ căn cứ (câu ngoài phạm vi). Gọi Claude qua Amazon Bedrock, vùng ap-southeast-1, hồ sơ
               suy luận Global (QĐ-064, QĐ-065). Cần gói `anthropic[bedrock]` và khóa AWS của người dùng IAM `thuctap-bedrock`
               (chính sách chỉ cho gọi đúng các mô hình trong MO_HINH_BEDROCK) do NGƯỜI DÙNG tự đặt — xem tao_client().
               Mã không đọc, không ghi khóa ở đâu cả. Có phí theo token: ước lượng ở uoc_phi(), số token thật lấy từ
               response.usage.

    python he_thong/tro_ly_luat/tra_loi.py "vượt đèn đỏ phạt bao nhiêu"                              # trích, miễn phí
    python he_thong/tro_ly_luat/tra_loi.py "vượt đèn đỏ phạt bao nhiêu" --claude                     # Haiku 4.5, có phí
    python he_thong/tro_ly_luat/tra_loi.py "vượt đèn đỏ phạt bao nhiêu" --claude --mo-hinh haiku-5.5
    python he_thong/tro_ly_luat/tra_loi.py "vượt đèn đỏ phạt bao nhiêu" --claude --huong-dan hd3    # bản hướng dẫn khác

Bản hướng dẫn (BAN_HUONG_DAN): hd1 gốc; hd2 thêm quy tắc đối chiếu bằng lời (QĐ-066, không tốt hơn); hd3 = hd1 + ngữ cảnh có
ghi chú ⟦kèm theo⟧ — trừ điểm / tước bằng / tịch thu / khắc phục do CODE tra từ khoản cuối Điều xử phạt rồi gắn vào đúng
điểm, khoản (TroLy._bang_che_tai, QĐ-067).
"""
import datetime as dt
import json
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tim_kiem import VB_XU_PHAT, BoTim  # noqa: E402

# tên ngắn -> mã hồ sơ suy luận Global trên Bedrock (ap-southeast-1). Chính sách IAM `thuctap-bedrock-goi-haiku` chỉ cho
# đúng hai hồ sơ này. Haiku 5.5: tài khoản đang bị hạn mức 0 token/phút, đã xin tăng 12/12/2026 (chờ AWS duyệt).
MO_HINH_BEDROCK = {
    'haiku-4.5': 'global.anthropic.claude-haiku-4-5-20251001-v1:0',
    'haiku-5.5': 'global.anthropic.claude-haiku-5-5',
}
MO_HINH = 'haiku-4.5'       # QĐ-065: tạm dùng 4.5 tới khi 5.5 mở, rồi chấm cả hai để chọn
# (vào, ra) USD / 1 triệu token, Bedrock hồ sơ Global ở Singapore, AWS Price List 08/12/2026
GIA_USD_MTOK = {'haiku-4.5': (1.0, 5.0), 'haiku-5.5': (0.10, 0.50)}
VUNG_BEDROCK = 'ap-southeast-1'
HO_SO_AWS = 'thuctap-bedrock'
SO_DOAN = 6                 # số đoạn lấy từ bước tìm
SUA_MOI_DOAN = 2            # tối đa số đoạn sửa đổi kèm mỗi đoạn gốc (xếp theo điểm với câu hỏi)
KY_TU_TOI_DA = 16000        # trần độ dài ngữ cảnh (~6–7 nghìn token tiếng Việt) để giữ phí mỗi câu thấp
SO_DOAN_TRICH = 3
R_KHOAN_BO_SUNG = re.compile(r'^\d+[a-zđ]?\.\s+(Ngoài việc bị|Tịch thu phương tiện)')
LUU_Y = ('Thông tin tham khảo, trích từ văn bản pháp luật đã thu thập; không thay cho tư vấn pháp lý hay quyết định của '
         'cơ quan có thẩm quyền.')

HUONG_DAN_HD1 = """Bạn là trợ lý tra cứu luật giao thông đường bộ trong ứng dụng Né Kẹt, dành cho người giao hàng bằng xe máy ở \
TP. Hồ Chí Minh. Người hỏi thường không rành thuật ngữ luật và đọc câu trả lời trên điện thoại.

Bạn nhận câu hỏi cùng các đoạn văn bản pháp luật trong thẻ <doan>. Quy tắc:
1. Chỉ trả lời từ các đoạn được đưa. Mọi con số (mức phạt, số điểm bị trừ, thời hạn, tốc độ, tuổi, ngày hiệu lực) phải lấy \
đúng như trong đoạn, chép nguyên cách viết của văn bản (ví dụ "từ 4.000.000 đồng đến 6.000.000 đồng"). Không dùng hiểu biết \
riêng để bổ sung con số hay quy định không có trong đoạn.
2. Ghi số đoạn làm căn cứ ngay sau ý đó, dạng [2] hoặc [2][5].
3. Đoạn có thuộc tính bi_sua là quy định đã bị văn bản khác sửa. Nếu đoạn sửa đổi tương ứng có trong ngữ cảnh (thuộc tính \
sua_cho trỏ tới nó) thì dùng nội dung đã sửa và nói ngắn gọn là quy định đã được sửa bởi văn bản nào, từ ngày nào. Nếu không \
có đoạn sửa đổi thì vẫn trả lời theo đoạn gốc nhưng nói rõ quy định này đã bị sửa đổi, con số có thể đã thay đổi.
4. Nếu các đoạn không đủ để trả lời, hoặc câu hỏi không thuộc luật giao thông đường bộ, thì đặt du_can_cu = false, nói thẳng \
là chưa có quy định phù hợp trong dữ liệu và gợi ý nơi hỏi (Cảnh sát giao thông, cơ quan có thẩm quyền, luật sư). Không đoán.
5. Mở đầu bằng câu trả lời trực tiếp (bị phạt bao nhiêu, có bị trừ điểm không, được hay không được), sau đó mới tới điều kiện \
và ngoại lệ quan trọng. Viết tiếng Việt thường ngày, ngắn gọn (thường dưới 150 từ), không dùng tiêu đề hay bảng.
6. Nếu mức xử lý khác nhau theo loại xe, ưu tiên xe mô tô, xe gắn máy (xe máy) trừ khi người hỏi nói loại xe khác."""

# Bản hd2 (QĐ-066, 12/12/2026): sửa theo các lỗi của Haiku 4.5 trên PHẦN CHỈNH — chọn nhầm khoản / ghép nhầm "điểm a, điểm b"
# ở khoản trừ điểm, thiếu chế tài bổ sung, từ chối nhầm, thiếu tên văn bản / số hiệu biển. Thêm trường doi_chieu viết trước
# câu trả lời để mô hình đối chiếu điểm - khoản trước khi chép số.
HUONG_DAN_HD2 = """Bạn là trợ lý tra cứu luật giao thông đường bộ trong ứng dụng Né Kẹt, dành cho người giao hàng bằng xe máy ở \
TP. Hồ Chí Minh. Người hỏi thường không rành thuật ngữ luật và đọc câu trả lời trên điện thoại.

Bạn nhận câu hỏi cùng các đoạn văn bản pháp luật trong thẻ <doan>. Quy tắc:
1. Chỉ trả lời từ các đoạn được đưa. Mọi con số (mức phạt, số điểm bị trừ, thời hạn, tốc độ, tuổi, ngày hiệu lực) phải lấy \
đúng như trong đoạn và chép nguyên cách viết của văn bản (viết "từ 4.000.000 đồng đến 6.000.000 đồng", không đổi thành \
"4 triệu"). Không dùng hiểu biết riêng để bổ sung con số hay quy định không có trong đoạn.
2. Chọn đúng quy định: tìm điểm, khoản mô tả ĐÚNG hành vi trong câu hỏi và đúng loại xe (mặc định xe mô tô, xe gắn máy, tức \
xe máy, trừ khi người hỏi nói loại xe khác). Khi nhiều khoản có hành vi gần giống nhau (khác mức nồng độ cồn, số người được \
chở, khung tốc độ, khung giờ, đối tượng…) thì so từng chi tiết với câu hỏi để chọn đúng khoản; không lấy mức phạt của khoản khác.
3. Trừ điểm và hình thức bổ sung: các khoản cuối của Điều xử phạt thường liệt kê theo kiểu "Thực hiện hành vi quy định tại \
điểm a khoản X … bị trừ điểm giấy phép lái xe N1 điểm; … điểm b khoản X … bị trừ điểm giấy phép lái xe N2 điểm". Chỉ lấy số \
điểm ở dòng nhắc ĐÚNG chữ cái của điểm VÀ đúng số khoản của hành vi đã chọn ở quy tắc 2. Nếu các đoạn có, nêu đủ mọi chế tài: \
phạt tiền, trừ điểm giấy phép lái xe, tước quyền sử dụng giấy phép lái xe, tịch thu phương tiện, biện pháp khắc phục hậu quả.
4. Trường doi_chieu (viết trước tra_loi, ngắn gọn, người hỏi không nhìn thấy): ghi hành vi khớp với điểm, khoản, Điều nào ở \
đoạn số mấy; dòng trừ điểm / hình thức bổ sung nào nhắc đúng điểm, khoản đó; quy định có bị sửa đổi không. Câu trả lời phải \
khớp với phần đối chiếu này.
5. Ghi số đoạn làm căn cứ ngay sau ý đó, dạng [2] hoặc [2][5]. Nêu tên văn bản làm căn cứ chính đúng như trong trich_dan (ví \
dụ "theo khoản 7 Điều 7 Nghị định số 168/2024/NĐ-CP"). Câu hỏi về biển báo, vạch kẻ đường thì nêu số hiệu biển, vạch nếu \
đoạn có.
6. Đoạn có thuộc tính bi_sua là quy định đã bị văn bản khác sửa. Nếu đoạn sửa đổi tương ứng có trong ngữ cảnh (thuộc tính \
sua_cho trỏ tới nó) thì dùng nội dung đã sửa và nói ngắn gọn là quy định đã được sửa bởi văn bản nào, từ ngày nào. Nếu không \
có đoạn sửa đổi thì vẫn trả lời theo đoạn gốc nhưng nói rõ quy định này đã bị sửa đổi, con số có thể đã thay đổi.
7. Trước khi kết luận thiếu căn cứ, đọc hết các đoạn. Người hỏi hay dùng từ đời thường thay cho thuật ngữ (ví dụ "bằng lái" là \
giấy phép lái xe, "biển có con số" có thể là biển hạn chế tốc độ); hãy hiểu đúng ý rồi tìm trong các đoạn. Câu hỏi có nhiều \
phần thì trả lời phần có căn cứ và nói rõ phần nào không có trong dữ liệu. Chỉ đặt du_can_cu = false khi KHÔNG có phần nào \
về luật giao thông đường bộ trả lời được từ các đoạn; khi đó nói thẳng là chưa có quy định phù hợp trong dữ liệu và gợi ý \
nơi hỏi (Cảnh sát giao thông, cơ quan có thẩm quyền, luật sư). Không đoán.
8. Mở đầu bằng câu trả lời trực tiếp (bị phạt bao nhiêu, có bị trừ điểm không, được hay không được) kèm khung áp dụng của mức \
phạt (ví dụ "chạy quá tốc độ quy định từ 05 km/h đến dưới 10 km/h"), sau đó mới tới điều kiện và ngoại lệ quan trọng. Viết \
tiếng Việt thường ngày, ngắn gọn (thường dưới 150 từ), không dùng tiêu đề hay bảng."""

_TRUONG = {
    'du_can_cu': {'type': 'boolean', 'description': 'các đoạn đủ căn cứ để trả lời câu hỏi'},
    'tra_loi': {'type': 'string', 'description': 'câu trả lời cho người hỏi, có [số đoạn] sau mỗi ý'},
    'dan': {'type': 'array', 'items': {'type': 'integer'}, 'description': 'số các đoạn đã dùng làm căn cứ'},
}
LUOC_DO_HD1 = {'type': 'object', 'properties': _TRUONG, 'required': ['du_can_cu', 'tra_loi', 'dan'],
               'additionalProperties': False}
LUOC_DO_HD2 = {'type': 'object',
               'properties': {'doi_chieu': {'type': 'string', 'description': 'đối chiếu hành vi với điểm, khoản, Điều '
                                                                             'và dòng trừ điểm / bổ sung (quy tắc 4)'},
                              **_TRUONG},
               'required': ['doi_chieu', 'du_can_cu', 'tra_loi', 'dan'], 'additionalProperties': False}
# Bản hd3 (QĐ-067): hd1 + 1 quy tắc đọc ghi chú ⟦kèm theo⟧ mà CODE gắn vào từng điểm/khoản (TroLy._bang_che_tai). hd2 cho thấy
# quy tắc bằng lời không gỡ được lỗi tham chiếu chéo "điểm b khoản 8" ↔ "điểm d khoản 13", nên để code tra thay mô hình.
HUONG_DAN_HD3 = HUONG_DAN_HD1 + """
7. Một số dòng trong đoạn có ghi chú ⟦kèm theo (…): …⟧ do hệ thống tự tra từ các khoản trừ điểm giấy phép lái xe, hình \
thức xử phạt bổ sung, biện pháp khắc phục hậu quả của cùng Điều và gắn vào đúng điểm, khoản được nhắc tới. Khi trả lời về \
một hành vi, lấy chế tài từ ghi chú ở ĐÚNG dòng của hành vi đó và ở dòng mở đầu khoản chứa nó, nêu đủ, chép đúng con số và \
điều kiện đi kèm, ghi số đoạn chứa dòng đó. Không lấy ghi chú của dòng khác. Dòng không có ghi chú thì không tự khẳng định \
là không bị trừ điểm hay không bị tước giấy phép lái xe."""

# bản -> (hướng dẫn hệ thống, lược đồ đầu ra, có gắn ghi chú chế tài vào ngữ cảnh không)
BAN_HUONG_DAN = {'hd1': (HUONG_DAN_HD1, LUOC_DO_HD1, False), 'hd2': (HUONG_DAN_HD2, LUOC_DO_HD2, False),
                 'hd3': (HUONG_DAN_HD3, LUOC_DO_HD1, True)}
HUONG_DAN_MAC_DINH = 'hd3'  # QĐ-067 (12/12/2026): hd3 đạt tiêu chí trên phần kiểm (đúng số 78,0% so với hd1 74,4%)

# --- Bảng chế tài kèm theo (QĐ-067) ---
R_NHAN_DIEM = re.compile(r'^([a-zđ]\d?)\)\s*(.*)$')
R_THAM_CHIEU = re.compile(r'quy định (?:tại|lại) (.*?)Điều này')     # 'lại': lỗi chính tả có thật ở khoản 5 Điều 14 NĐ 168
R_DIEM_KHOAN = re.compile(r'điểm\s+([a-zđ]\d?)(?![\wđ])|khoản\s+(\d+[a-zđ]?)(?![\wđ])')
R_MO_DAU_CHUAN = re.compile(r'^Thực hiện (một trong các )?hành vi( vi phạm)? $')
R_SUA_DIEM = re.compile(r'(Sửa đổi, bổ sung|Bãi bỏ)\s+((?:điểm [a-zđ]\d?,?\s*)+)khoản (\d+[a-zđ]?)(?![\wđ])')


def tach_tham_chieu(chuoi):
    """'điểm b khoản 3; khoản 5; điểm b, điểm c khoản 6' -> [('3','b'), ('5',None), ('6','b'), ('6','c')]."""
    ra, cho = [], []
    for m in R_DIEM_KHOAN.finditer(chuoi):
        if m.group(1):
            cho.append(m.group(1))
        else:
            ra += [(m.group(2), x) for x in cho] if cho else [(m.group(2), None)]
            cho = []
    return ra


def tach_muc_che_tai(noi_dung_muc, tich_thu=False):
    """Một mục 'a) Thực hiện hành vi quy định tại … Điều này bị …' -> [(danh sách (khoản, điểm) được nhắc, chế tài), …] —
    mỗi câu trong mục một phần tử (khoản 18 Điều 32 có mục hai câu). Rỗng nếu mục không phải dạng tham chiếu (ví dụ mục ở
    khoản Tịch thu chỉ mô tả hành vi). tich_thu=True: câu thuộc khoản 'Tịch thu phương tiện …' — câu có tham chiếu mà
    không có phần chế tài phía sau ('Tịch thu … tái phạm hành vi … quy định tại khoản 12 Điều này') vẫn nhận, chép cả câu."""
    return [x for c in re.split(r'\.\s+(?=Thực hiện|Tái phạm)', noi_dung_muc) if (x := _tach_cau_che_tai(c, tich_thu))]


def _tach_cau_che_tai(cau, tich_thu=False):
    """Chế tài chép NGUYÊN VĂN phần sau 'Điều này' cuối; nếu phần trước tham chiếu không phải câu mở đầu chuẩn (có điều
    kiện như 'Tái phạm', 'Ngoài việc bị phạt tiền, cá nhân …') thì chép cả câu."""
    t = cau.strip().rstrip(';.,').strip().rstrip('"”').rstrip(';.,').strip()
    ms = list(R_THAM_CHIEU.finditer(t))
    if not ms:
        return None
    sau = t[ms[-1].end():].strip()
    rong_tich_thu = tich_thu and not sau
    if not (rong_tich_thu or re.match(r'^(còn bị|bị|buộc|phải|trong trường hợp|mà|thì|nếu)\b', sau)):
        return None
    ds = [x for m in ms for x in tach_tham_chieu(m.group(1)) if not re.search(r'Điều\s+\d', m.group(1))]
    if not ds:
        return None
    giua = [t[a.end():b.start()] for a, b in zip(ms, ms[1:])]
    chuan = R_MO_DAU_CHUAN.match(t[:ms[0].start()]) and all(re.fullmatch(r'[;,]?\s*(và|hoặc)?\s*', g) for g in giua)
    return ds, (sau if chuan and not rong_tich_thu else t)


def _chu(v):
    return '' if v is None or (isinstance(v, float) and v != v) else str(v)


def uoc_phi(tok_vao, tok_ra, mo_hinh=MO_HINH):
    v, r = GIA_USD_MTOK[mo_hinh]
    return (tok_vao * v + tok_ra * r) / 1e6


def tao_client():
    """Client Bedrock. Khóa KHÔNG nằm trong mã hay tệp của dự án:
    - trên VPS: AWS_ACCESS_KEY_ID / AWS_SECRET_ACCESS_KEY của `thuctap-bedrock` trong he_thong/vps/api.env (hook chặn khỏi git);
    - ở máy: hồ sơ AWS `thuctap-bedrock` (người dùng tự chạy `aws configure --profile thuctap-bedrock`), đổi tên hồ sơ bằng
      biến TRO_LY_LUAT_AWS_PROFILE. Cố ý KHÔNG rơi về hồ sơ default, để khỏi lỡ dùng một khóa có quyền rộng hơn."""
    from anthropic import AnthropicBedrock               # chỉ cần khi gọi mô hình
    if os.environ.get('AWS_ACCESS_KEY_ID'):
        return AnthropicBedrock(aws_region=VUNG_BEDROCK)
    return AnthropicBedrock(aws_region=VUNG_BEDROCK, aws_profile=os.environ.get('TRO_LY_LUAT_AWS_PROFILE', HO_SO_AWS))


class TroLy:
    def __init__(self, bo=None):
        self.bo = bo or BoTim.nap()
        self._client = None                               # client Bedrock, tạo ở lần gọi Claude đầu tiên
        self.vi_tri = {m: i for i, m in enumerate(self.bo.doan['ma_doan'])}
        # chiều ngược: đoạn sửa đổi -> các đoạn gốc nó sửa. Tìm trúng đoạn sửa (NĐ 238 Điều 4 chỉ chép lại điểm b) thì phải
        # kéo theo đoạn gốc (NĐ 168 khoản 3 Điều 14 có câu dẫn chứa MỨC PHẠT), không thì thiếu con số (29/11).
        self.goc_cua = {}
        for i, ds in enumerate(self.bo.doan['doan_sua']):
            for m in ds:
                if m in self.vi_tri:
                    self.goc_cua.setdefault(self.vi_tri[m], []).append(i)
        # Điều xử phạt của NĐ 168 để hình thức bổ sung / tịch thu / TRỪ ĐIỂM ở các khoản cuối ('13. Ngoài việc bị áp dụng
        # hình thức xử phạt, … còn bị trừ điểm…: d) Thực hiện hành vi quy định tại … khoản 7 Điều này bị trừ 04 điểm'):
        # tìm trúng khoản phạt tiền thì kéo kèm khoản bổ sung có nhắc tới nó.
        self.bo_sung = {}
        dl = self.bo.doan
        for i in np.flatnonzero(dl['ma_vb'].isin(VB_XU_PHAT).to_numpy()):
            dong = dl.at[i, 'noi_dung'].split('\n')
            if len(dong) > 1 and R_KHOAN_BO_SUNG.match(dong[1]):
                self.bo_sung.setdefault((dl.at[i, 'ma_vb'], dl.at[i, 'dieu']), []).append(int(i))
        self.che_tai, self.che_tai_canh_bao = self._bang_che_tai()

    def _bang_che_tai(self):
        """(văn bản, Điều) -> {(khoản, điểm hoặc None = cả khoản): [ghi chú]} từ các khoản bổ sung / trừ điểm / khắc phục
        (QĐ-067). Mục đã bị NĐ 238 sửa thì dùng nội dung sửa; mục bị bãi bỏ thì bỏ. Văn bản sửa có tiêu đề không tách được
        thì KHÔNG gắn số cũ của cả khoản đó, chỉ ghi vào danh sách cảnh báo."""
        dl = self.bo.doan
        bang, canh_bao = {}, []
        for (vb, dieu), ds in self.bo_sung.items():
            theo_khoan = {}                                   # khoản -> {'muc': {chữ: nội dung}, 'sua': {ma_doan: i}}
            for j in ds:
                k = theo_khoan.setdefault(str(dl.at[j, 'khoan']), {'muc': {}, 'sua': {}, 'ghi_sua': {}})
                dong = dl.at[j, 'noi_dung'].split('\n')
                k['dau'] = re.sub(r'^\d+[a-zđ]?\.\s+', '', dong[1]) if len(dong) > 1 else ''
                for ln in dong[2:]:
                    m = R_NHAN_DIEM.match(ln)
                    if m:
                        k['muc'][m.group(1)] = m.group(2)
                for ma in dl.at[j, 'doan_sua']:
                    if ma in self.vi_tri:
                        k['sua'][ma] = self.vi_tri[ma]
            for khoan, k in theo_khoan.items():
                bo_qua = False
                for i in k['sua'].values():
                    nd, td = dl.at[i, 'noi_dung'], dl.at[i, 'trich_dan']
                    m = R_SUA_DIEM.search(nd)
                    if not m or m.group(3) != khoan:
                        canh_bao.append(f'{vb} Điều {dieu} khoản {khoan}: không tách được văn bản sửa {td}')
                        bo_qua = True
                        continue
                    chu = re.findall(r'điểm ([a-zđ]\d?)', m.group(2))
                    if m.group(1) == 'Bãi bỏ':
                        for c in chu:
                            k['muc'].pop(c, None)
                        continue
                    moi = {}
                    for ln in nd[m.end():].split('\n'):
                        x = R_NHAN_DIEM.match(ln.strip().lstrip('"“'))
                        if x:
                            moi[x.group(1)] = x.group(2)
                    if set(moi) != set(chu):
                        canh_bao.append(f'{vb} Điều {dieu} khoản {khoan}: văn bản sửa {td} nêu điểm {chu} nhưng tách được '
                                        f'{sorted(moi)}')
                        bo_qua = True
                        continue
                    for c, v in moi.items():
                        k['muc'][c] = v
                        k['ghi_sua'][c] = td
                if bo_qua:
                    continue
                tich_thu = k['dau'].startswith('Tịch thu')
                # khoản một câu, không chia điểm ('15. Ngoài việc bị phạt tiền, … quy định tại khoản 14 Điều này … tước …')
                muc = k['muc'] or {None: k['dau']}
                for chu, nd in muc.items():
                    nguon = f'điểm {chu} khoản {khoan} Điều này' if chu else f'khoản {khoan} Điều này'
                    if chu in k['ghi_sua']:
                        nguon += f', đã sửa bởi {k["ghi_sua"][chu]}'
                    if chu and tich_thu:                      # mục của khoản Tịch thu: ghép câu dẫn để còn nghĩa
                        nd = f'{k["dau"]} {nd}'
                    for ds_kd, che in tach_muc_che_tai(nd, tich_thu):
                        for kh_dk in ds_kd:
                            bang.setdefault((vb, dieu), {}).setdefault(kh_dk, []).append(f'⟦kèm theo ({nguon}): {che}⟧')
        return bang, canh_bao

    def gan_che_tai(self, i):
        """[[số dòng, ghi chú], …] cho đoạn i: dòng 1 (mở đầu khoản) nhận ghi chú của cả khoản, dòng 'x) …' nhận ghi chú của
        điểm x. Rỗng nếu Điều của đoạn không có bảng chế tài."""
        r = self.bo.doan.iloc[i]
        bang = self.che_tai.get((r['ma_vb'], r['dieu']))
        if not bang or r['khoan'] is None or r['khoan'] != r['khoan']:
            return []
        khoan, ra = str(r['khoan']), []
        for n, ln in enumerate(r['noi_dung'].split('\n')):
            if n == 0:
                continue
            m = R_NHAN_DIEM.match(ln)
            khoa = (khoan, None) if n == 1 else ((khoan, m.group(1)) if m else None)
            ra += [[n, g] for g in bang.get(khoa, [])]
        return ra

    def ngu_canh(self, cau, k=SO_DOAN):
        """Danh sách đoạn (dict) đưa cho mô hình, đánh số từ 1, theo NHÓM: mỗi đoạn tìm được (nguon='tim') đi kèm
        (nguon='kem') tối đa SUA_MOI_DOAN đoạn sửa đổi nó, hoặc — nếu chính nó là đoạn sửa — đoạn gốc nó sửa. Đoạn sửa mang
        sua_cho = số của đoạn gốc. Thêm cả nhóm cho tới khi vượt KY_TU_TOI_DA (nhóm đầu luôn có)."""
        s = self.bo.diem(cau)
        top = [int(i) for i in np.argsort(-s)[:k] if s[i] > 0]
        da, nhom = set(), []

        def muc(i, nguon):
            r = self.bo.doan.iloc[i]
            da.add(i)
            return {'i': i, 'ma_doan': r['ma_doan'], 'trich_dan': r['trich_dan'], 'noi_dung': r['noi_dung'],
                    'hieu_luc_tu': _chu(r['hieu_luc_tu']), 'tinh_trang': _chu(r['tinh_trang']), 'url': _chu(r['url']),
                    'bi_sua': list(r['bi_sua_boi']), 'nguon': nguon, 'diem': float(s[i]), 'sua_cho_i': None,
                    'che_tai': self.gan_che_tai(i)}

        for i in top:
            if i in da:
                continue
            g = [muc(i, 'tim')]
            sua = [self.vi_tri[m] for m in self.bo.doan.iloc[i]['doan_sua'] if m in self.vi_tri]
            for j in sorted((j for j in sua if j not in da), key=lambda j: -s[j])[:SUA_MOI_DOAN]:
                g.append({**muc(j, 'kem'), 'sua_cho_i': i})
            goc = [j for j in self.goc_cua.get(i, []) if j not in da]
            if goc:
                j = max(goc, key=lambda j: s[j])
                g[0]['sua_cho_i'] = j
                g.append(muc(j, 'kem'))
            for x in list(g):                               # khoản trừ điểm / bổ sung của mọi khoản phạt trong nhóm
                r = self.bo.doan.iloc[x['i']]
                if r['khoan'] is None or r['khoan'] != r['khoan']:
                    continue
                nhac = re.compile(rf'khoản {re.escape(str(r["khoan"]))}(?![\d\w])')
                bs = [j for j in self.bo_sung.get((r['ma_vb'], r['dieu']), [])
                      if j not in da and j != x['i'] and nhac.search(self.bo.doan.at[j, 'noi_dung'])]
                for j in sorted(bs, key=lambda j: -s[j])[:SUA_MOI_DOAN]:
                    g.append(muc(j, 'kem'))
            nhom.append(g)
        ra, tong = [], 0
        for g in nhom:
            tong += sum(len(d['noi_dung']) for d in g)
            if ra and tong > KY_TU_TOI_DA:
                break
            ra += g
        so_cua = {d['i']: n for n, d in enumerate(ra, 1)}
        for n, d in enumerate(ra, 1):
            d['so'] = n
            d['sua_cho'] = so_cua.get(d.pop('sua_cho_i'))
            d['kem_cua'] = None
        for d in ra:                                        # đoạn kèm thuộc đoạn 'tim' đứng trước nó gần nhất
            if d['nguon'] == 'tim':
                cha = d['so']
            else:
                d['kem_cua'] = cha
        return ra

    @staticmethod
    def dinh_dang(doan, gan_che_tai=False):
        """gan_che_tai=True (bản hd3): chèn ghi chú ⟦kèm theo⟧ vào cuối dòng điểm/khoản tương ứng (QĐ-067)."""
        khoi = []
        for d in doan:
            tt = [f'so="{d["so"]}"', f'trich_dan="{d["trich_dan"]}"', f'hieu_luc_tu="{d["hieu_luc_tu"]}"',
                  f'tinh_trang="{d["tinh_trang"]}"']
            if d['bi_sua']:
                tt.append(f'bi_sua="{"; ".join(d["bi_sua"])}"')
            if d['sua_cho']:
                tt.append(f'sua_cho="{d["sua_cho"]}"')
            nd = d['noi_dung']
            if gan_che_tai and d.get('che_tai'):
                dong = nd.split('\n')
                for n, g in d['che_tai']:
                    dong[n] += ' ' + g
                nd = '\n'.join(dong)
            khoi.append(f'<doan {" ".join(tt)}>\n{nd}\n</doan>')
        return '\n'.join(khoi)

    def tra_loi(self, cau, che_do='trich', hom_nay=None, mo_hinh=MO_HINH, huong_dan=HUONG_DAN_MAC_DINH):
        doan = self.ngu_canh(cau)
        if che_do == 'claude':
            return self._claude(cau, doan, hom_nay or dt.date.today().isoformat(), mo_hinh, huong_dan)
        return {'cau_hoi': cau, 'che_do': 'trich', 'du_can_cu': None, 'luu_y': LUU_Y, 'ngu_canh': doan, **self._trich(doan)}

    def _trich(self, doan):
        """Nguyên văn SO_DOAN_TRICH đoạn tìm được đầu tiên + các đoạn kèm của chúng (sửa đổi / gốc)."""
        top = {d['so'] for d in doan if d['nguon'] == 'tim'}
        top = set(sorted(top)[:SO_DOAN_TRICH])
        ds = [d for d in doan if d['so'] in top or d['kem_cua'] in top]
        chu = '\n\n'.join(f'[{d["so"]}] {d["trich_dan"]}' + (' (đã bị sửa đổi)' if d['bi_sua'] else '')
                          + (f' (sửa đổi đoạn [{d["sua_cho"]}])' if d['sua_cho'] else '') + f'\n{d["noi_dung"]}' for d in ds)
        return {'tra_loi': chu, 'dan': [self._nguon(d) for d in ds]}

    @staticmethod
    def _nguon(d):
        return {k: d[k] for k in ('so', 'trich_dan', 'url', 'hieu_luc_tu', 'bi_sua', 'sua_cho', 'ma_doan')}

    def _claude(self, cau, doan, hom_nay, mo_hinh=MO_HINH, huong_dan=HUONG_DAN_MAC_DINH):
        if self._client is None:
            self._client = tao_client()
        he_thong, luoc_do, gan = BAN_HUONG_DAN[huong_dan]
        noi = (f'Hôm nay là {hom_nay}.\n\n<cac_doan>\n{self.dinh_dang(doan, gan)}\n</cac_doan>\n\n'
               f'<cau_hoi>{cau}</cau_hoi>')
        # Bỏ beta server-side-fallback / fallbacks (tính năng của Claude API, QĐ-065). Giữ structured outputs: Bedrock hỗ
        # trợ output_config.format cho Haiku 4.5.
        r = self._client.messages.create(
            model=MO_HINH_BEDROCK[mo_hinh], max_tokens=8000, system=he_thong,
            output_config={'format': {'type': 'json_schema', 'schema': luoc_do}},
            messages=[{'role': 'user', 'content': noi}])
        tok_vao, tok_ra = r.usage.input_tokens, r.usage.output_tokens
        ra = {'cau_hoi': cau, 'che_do': 'claude', 'mo_hinh': mo_hinh, 'ma_mo_hinh': r.model, 'huong_dan': huong_dan,
              'luu_y': LUU_Y, 'ngu_canh': doan, 'token_vao': tok_vao, 'token_ra': tok_ra,
              'phi_usd_uoc': uoc_phi(tok_vao, tok_ra, mo_hinh), 'stop_reason': r.stop_reason}
        if r.stop_reason in ('refusal', 'max_tokens'):     # mô hình từ chối / bị cắt: trả nguyên văn các đoạn
            ra.update({'du_can_cu': None, 'loi': r.stop_reason, 'che_do': 'trich', **self._trich(doan)})
            return ra
        kq = json.loads(next(b.text for b in r.content if b.type == 'text'))
        theo_so = {d['so']: d for d in doan}
        so_dan = sorted({int(x) for x in kq['dan']} | {int(x) for x in re.findall(r'\[(\d+)\]', kq['tra_loi'])})
        ra.update({'du_can_cu': kq['du_can_cu'], 'tra_loi': kq['tra_loi'], 'doi_chieu': kq.get('doi_chieu'),
                   'dan': [self._nguon(theo_so[n]) for n in so_dan if n in theo_so],
                   'dan_la': [n for n in so_dan if n not in theo_so]})       # số đoạn không tồn tại = mô hình bịa
        return ra


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
    a = sys.argv[1:]
    mo_hinh = a[a.index('--mo-hinh') + 1] if '--mo-hinh' in a else MO_HINH
    hd = a[a.index('--huong-dan') + 1] if '--huong-dan' in a else HUONG_DAN_MAC_DINH
    if mo_hinh not in MO_HINH_BEDROCK:
        sys.exit(f'--mo-hinh phải là một trong {sorted(MO_HINH_BEDROCK)}')
    if hd not in BAN_HUONG_DAN:
        sys.exit(f'--huong-dan phải là một trong {sorted(BAN_HUONG_DAN)}')
    cau = ' '.join(x for i, x in enumerate(a)
                   if not x.startswith('--') and not (i and a[i - 1] in ('--mo-hinh', '--huong-dan')))
    kq = TroLy().tra_loi(cau, che_do='claude' if '--claude' in sys.argv else 'trich', mo_hinh=mo_hinh, huong_dan=hd)
    print(kq['tra_loi'])
    print('\n' + kq['luu_y'])
    if kq['che_do'] == 'claude':
        print(f'\n[{kq["mo_hinh"]}] đủ căn cứ: {kq["du_can_cu"]} | token vào {kq["token_vao"]}, ra {kq["token_ra"]} | '
              f'~{kq["phi_usd_uoc"]:.4f} USD')
        for d in kq['dan']:
            print(f'  [{d["so"]}] {d["trich_dan"]}')


if __name__ == '__main__':
    main()
