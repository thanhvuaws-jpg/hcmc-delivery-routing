# API định tuyến + dự báo + web demo (QĐ-062). Build trên VPS trong /opt/thuctap/ma (day_len_vps.py gửi lên).
# Chỉ chứa MÃ; dữ liệu gắn vào lúc chạy, chỉ đọc (docker-compose.yml), nên cập nhật dữ liệu không phải build lại.
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONIOENCODING=utf-8

WORKDIR /app
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt \
    && useradd --system --uid 10001 --no-create-home api

COPY he_thong /app/he_thong
COPY dinh_tuyen /app/dinh_tuyen
COPY xu_ly /app/xu_ly

USER api
EXPOSE 8770
# Trang "/" là giao diện tĩnh, không cần mật khẩu: dùng để biết API đã nạp xong đồ thị chưa.
HEALTHCHECK --interval=30s --timeout=10s --start-period=90s --retries=3 \
    CMD python -c "import urllib.request as u; u.urlopen('http://127.0.0.1:8770/', timeout=8)"
# Nghe 0.0.0.0 TRONG container (mạng riêng, không gắn cổng ra máy chủ). may_chu.py tự dừng nếu thiếu API_MAT_KHAU.
CMD ["python", "he_thong/api/may_chu.py", "--host=0.0.0.0", "--cong=8770"]
