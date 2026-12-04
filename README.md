<h2 align="center">
    <a href="https://dainam.edu.vn/vi/khoa-cong-nghe-thong-tin">
    🎓 Faculty of Information Technology (DaiNam University)
    </a>
</h2>
<h2 align="center">
    PLATFORM ERP
</h2>
<div align="center">
    <p align="center">
        <img src="docs/logo/aiotlab_logo.png" alt="AIoTLab Logo" width="170"/>
        <img src="docs/logo/fitdnu_logo.png" alt="AIoTLab Logo" width="180"/>
        <img src="docs/logo/dnu_logo.png" alt="DaiNam University Logo" width="200"/>
    </p>

[![AIoTLab](https://img.shields.io/badge/AIoTLab-green?style=for-the-badge)](https://www.facebook.com/DNUAIoTLab)
[![Faculty of Information Technology](https://img.shields.io/badge/Faculty%20of%20Information%20Technology-blue?style=for-the-badge)](https://dainam.edu.vn/vi/khoa-cong-nghe-thong-tin)
[![DaiNam University](https://img.shields.io/badge/DaiNam%20University-orange?style=for-the-badge)](https://dainam.edu.vn)

</div>

## 📖 1. Giới thiệu
Platform ERP được áp dụng vào học phần Thực tập doanh nghiệp dựa trên mã nguồn mở Odoo 20.0 Community.

## 🔧 2. Các công nghệ được sử dụng
<div align="center">

### Hệ điều hành
[![Ubuntu](https://img.shields.io/badge/Ubuntu-E95420?style=for-the-badge&logo=ubuntu&logoColor=white)](https://ubuntu.com/)
### Công nghệ chính
[![Odoo](https://img.shields.io/badge/Odoo-714B67?style=for-the-badge&logo=odoo&logoColor=white)](https://www.odoo.com/)
[![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)](https://developer.mozilla.org/en-US/docs/Web/JavaScript)
[![XML](https://img.shields.io/badge/XML-FF6600?style=for-the-badge&logo=codeforces&logoColor=white)](https://www.w3.org/XML/)
### Cơ sở dữ liệu
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
</div>

## 🚀 3. Các project đã thực hiện dựa trên Platform

Một số project sinh viên đã thực hiện
- #### [Khoá 15](./docs/projects/K15/README.md)
- #### [Khoá 16](./docs/projects/K16/README.md)
- #### [Khoá 17](./docs/projects/K17/README.md)
## ⚙️ 4. Cài đặt

### 4.1. Chạy trên Ubuntu trong WSL 2

Trên Windows, cài ứng dụng [Ubuntu của Canonical từ Microsoft Store](https://apps.microsoft.com/detail/9pdxgncfsczv) và kiểm tra Ubuntu đang dùng WSL 2. Trong cửa sổ Ubuntu, chạy:

```bash
git clone https://github.com/FIT-DNU/Business-Internship.git
cd Business-Internship
./start.sh
```

Nếu Ubuntu chưa có Git, chạy `sudo apt update && sudo apt install -y git` trước khi clone. Lần đầu chạy, script cài các gói hệ thống còn thiếu, thiết lập Python 3.12 và PostgreSQL, rồi tạo cơ sở dữ liệu `ttdn_odoo20` và cài các module học phần. Nhập mật khẩu Ubuntu nếu sudo yêu cầu.

Mở [http://localhost:8069/web/login](http://localhost:8069/web/login). Tài khoản quản trị ban đầu của cơ sở dữ liệu mới là `admin` / `admin`. Đổi mật khẩu sau lần đăng nhập đầu tiên.

Các buổi sau, chạy lại `./start.sh` từ thư mục repo. Nhấn `Ctrl+C` để dừng máy chủ. Nếu cần đổi cổng, chỉnh `http_port` trong `odoo-wsl.conf`.

### 4.2. Chạy với PostgreSQL trong Docker

Trên máy đã có Python 3.12 và Docker Compose, có thể dùng `docker compose up -d --wait` để chạy PostgreSQL 16. Chuẩn bị môi trường Python theo [tài liệu Odoo 20](https://www.odoo.com/documentation/20.0/administration/on_premise/source.html), cài `requirements.txt` rồi sao chép `odoo.conf.template` thành `odoo.conf`.

```bash
python odoo-bin.py -c odoo.conf -d ttdn_odoo20 \
  -i nhan_su,quan_ly_van_ban,auto_backup,muk_web_theme \
  --without-demo --stop-after-init
python odoo-bin.py -c odoo.conf -d ttdn_odoo20
```

Nếu dùng chức năng sao lưu, cài `pg_dump` cùng phiên bản chính với PostgreSQL.

Giao diện MuK và các module phụ thuộc được lấy từ [MuK IT 20.0](https://github.com/muk-it/odoo-modules/tree/974a74e57b678c82d976fa1addc96a7aa5203e54).

## 📝 5. License

© 2024 AIoTLab, Faculty of Information Technology, DaiNam University. All rights reserved.

---
