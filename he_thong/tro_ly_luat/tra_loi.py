"""
Trả lời câu hỏi luật giao thông của shipper (QĐ-030, QĐ-049): câu hỏi -> đoạn luật liên quan (tim_kiem.BoTim) + đoạn văn bản
sửa đổi của chúng -> câu trả lời có dẫn nguồn.

Hai chế độ:
  - 'trich'  : không gọi mô hình, không tốn phí. Trả nguyên văn vài đoạn liên quan nhất kèm trích dẫn. Dùng khi chưa có khóa API
               hoặc khi gọi mô hình lỗi.
  - 'claude' : gửi câu hỏi + các đoạn cho Claude, bắt trả lời CHỈ từ các đoạn, dẫn [số đoạn], dùng nội dung đã sửa đổi, nói rõ
               khi các đoạn không đủ căn cứ (câu ngoài phạm vi). Cần gói `anthropic` và khóa API do NGƯỜI DÙNG tự đặt
               (biến môi trường ANTHROPIC_API_KEY hoặc `ant auth login`) — mã không đọc, không ghi khóa ở đâu cả.
               Có phí theo token: ước lượng ở uoc_phi(), số thật lấy từ response.usage.

    python he_thong/tro_ly_luat/tra_loi.py "vượt đèn đỏ phạt bao nhiêu"            # chế độ trích, miễn phí
    python he_thong/tro_ly_luat/tra_loi.py "vượt đèn đỏ phạt bao nhiêu" --claude   # gọi Claude, có phí
"""
import datetime as dt
import json
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tim_kiem import VB_XU_PHAT, BoTim  # noqa: E402

MO_HINH = 'claude-opus-5-5'
GIA_USD_MTOK = {'claude-opus-5-5': (4.0, 20.0)}          # (vào, ra) USD / 1 triệu token, bảng giá 11/2026
SO_DOAN = 6                 # số đoạn lấy từ bước tìm
SUA_MOI_DOAN = 2            # tối đa số đoạn sửa đổi kèm mỗi đoạn gốc (xếp theo điểm với câu hỏi)
KY_TU_TOI_DA = 16000        # trần độ dài ngữ cảnh (~6–7 nghìn token tiếng Việt) để giữ phí mỗi câu thấp
SO_DOAN_TRICH = 3
R_KHOAN_BO_SUNG = re.compile(r'^\d+[a-zđ]?\.\s+(Ngoài việc bị|Tịch thu phương tiện)')
LUU_Y = ('Thông tin tham khảo, trích từ văn bản pháp luật đã thu thập; không thay cho tư vấn pháp lý hay quyết định của '
         'cơ quan có thẩm quyền.')

HUONG_DAN = """Bạn là trợ lý tra cứu luật giao thông đường bộ trong ứng dụng Né Kẹt, dành cho người giao hàng bằng xe máy ở \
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

LUOC_DO = {
    'type': 'object',
    'properties': {
        'du_can_cu': {'type': 'boolean', 'description': 'các đoạn đủ căn cứ để trả lời câu hỏi'},
        'tra_loi': {'type': 'string', 'description': 'câu trả lời cho người hỏi, có [số đoạn] sau mỗi ý'},
        'dan': {'type': 'array', 'items': {'type': 'integer'}, 'description': 'số các đoạn đã dùng làm căn cứ'},
    },
    'required': ['du_can_cu', 'tra_loi', 'dan'],
    'additionalProperties': False,
}


def _chu(v):
    return '' if v is None or (isinstance(v, float) and v != v) else str(v)


def uoc_phi(tok_vao, tok_ra, mo_hinh=MO_HINH):
    v, r = GIA_USD_MTOK[mo_hinh]
    return (tok_vao * v + tok_ra * r) / 1e6


class TroLy:
    def __init__(self, bo=None):
        self.bo = bo or BoTim.nap()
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
                    'bi_sua': list(r['bi_sua_boi']), 'nguon': nguon, 'diem': float(s[i]), 'sua_cho_i': None}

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
    def dinh_dang(doan):
        khoi = []
        for d in doan:
            tt = [f'so="{d["so"]}"', f'trich_dan="{d["trich_dan"]}"', f'hieu_luc_tu="{d["hieu_luc_tu"]}"',
                  f'tinh_trang="{d["tinh_trang"]}"']
            if d['bi_sua']:
                tt.append(f'bi_sua="{"; ".join(d["bi_sua"])}"')
            if d['sua_cho']:
                tt.append(f'sua_cho="{d["sua_cho"]}"')
            khoi.append(f'<doan {" ".join(tt)}>\n{d["noi_dung"]}\n</doan>')
        return '\n'.join(khoi)

    def tra_loi(self, cau, che_do='trich', hom_nay=None):
        doan = self.ngu_canh(cau)
        if che_do == 'claude':
            return self._claude(cau, doan, hom_nay or dt.date.today().isoformat())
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

    def _claude(self, cau, doan, hom_nay):
        import anthropic                                  # chỉ cần khi gọi mô hình
        client = anthropic.Anthropic()                   # khóa lấy từ môi trường / hồ sơ `ant auth login` của người dùng
        noi = (f'Hôm nay là {hom_nay}.\n\n<cac_doan>\n{self.dinh_dang(doan)}\n</cac_doan>\n\n'
               f'<cau_hoi>{cau}</cau_hoi>')
        # fallbacks="default": nếu bộ lọc an toàn từ chối nhầm, máy chủ tự chạy lại yêu cầu trên mô hình dự phòng
        # do Anthropic chọn (beta server-side-fallback-2026-07-01); câu trả lời khi đó do mô hình khác viết.
        r = client.beta.messages.create(
            model=MO_HINH, max_tokens=8000, system=HUONG_DAN,
            betas=['server-side-fallback-2026-07-01'], fallbacks='default',
            output_config={'format': {'type': 'json_schema', 'schema': LUOC_DO}},
            messages=[{'role': 'user', 'content': noi}])
        tok_vao, tok_ra = r.usage.input_tokens, r.usage.output_tokens
        ra = {'cau_hoi': cau, 'che_do': 'claude', 'mo_hinh': r.model, 'luu_y': LUU_Y, 'ngu_canh': doan,
              'token_vao': tok_vao, 'token_ra': tok_ra, 'phi_usd_uoc': uoc_phi(tok_vao, tok_ra), 'stop_reason': r.stop_reason}
        if r.stop_reason in ('refusal', 'max_tokens'):     # cả chuỗi dự phòng cũng từ chối / bị cắt: trả nguyên văn
            ra.update({'du_can_cu': None, 'loi': r.stop_reason, 'che_do': 'trich', **self._trich(doan)})
            return ra
        kq = json.loads(next(b.text for b in r.content if b.type == 'text'))
        theo_so = {d['so']: d for d in doan}
        so_dan = sorted({int(x) for x in kq['dan']} | {int(x) for x in re.findall(r'\[(\d+)\]', kq['tra_loi'])})
        ra.update({'du_can_cu': kq['du_can_cu'], 'tra_loi': kq['tra_loi'],
                   'dan': [self._nguon(theo_so[n]) for n in so_dan if n in theo_so],
                   'dan_la': [n for n in so_dan if n not in theo_so]})       # số đoạn không tồn tại = mô hình bịa
        return ra


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    cau = ' '.join(a for a in sys.argv[1:] if not a.startswith('--'))
    kq = TroLy().tra_loi(cau, che_do='claude' if '--claude' in sys.argv else 'trich')
    print(kq['tra_loi'])
    print('\n' + kq['luu_y'])
    if kq['che_do'] == 'claude':
        print(f'\n[{kq["mo_hinh"]}] đủ căn cứ: {kq["du_can_cu"]} | token vào {kq["token_vao"]}, ra {kq["token_ra"]} | '
              f'~{kq["phi_usd_uoc"]:.4f} USD')
        for d in kq['dan']:
            print(f'  [{d["so"]}] {d["trich_dan"]}')


if __name__ == '__main__':
    main()
