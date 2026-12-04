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

Một số project sinh viên đã thực hiện:
- #### [Khoá 15](./docs/projects/K15/README.md)
- #### [Khoá 16](./docs/projects/K16/README.md)
- #### [Khoá 17](./docs/projects/K17/README.md)
## ⚙️ 4. Cài đặt

### 4.1. Chuẩn bị môi trường

Cần Python 3.12 trở lên và Docker Compose để chạy PostgreSQL 16. Bộ thư viện cài từ mã nguồn theo [tài liệu Odoo 20](https://www.odoo.com/documentation/20.0/administration/on_premise/source.html).

Chạy các lệnh sau trong thư mục dự án trên Ubuntu:

```bash
sudo apt-get install build-essential python3.12-dev python3.12-venv libldap2-dev libsasl2-dev libpq-dev
python3.12 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
```

### 4.2. Tạo database thực hành

```bash
docker compose up -d --wait
cp odoo.conf.template odoo.conf
python odoo-bin.py -c odoo.conf -d ttdn_odoo20 -i nhan_su,quan_ly_van_ban,auto_backup,muk_web_theme --without-demo --stop-after-init
```

PostgreSQL chạy ở `127.0.0.1:5431` với volume riêng cho Odoo 20. Khi đổi `POSTGRES_USER` hoặc `POSTGRES_PASSWORD`, đặt giá trị tương ứng trong `odoo.conf` trước lần khởi tạo đầu tiên. Nếu dùng chức năng sao lưu, cài `pg_dump` cùng phiên bản chính với máy chủ PostgreSQL và đặt công cụ đó trong `PATH` hoặc cấu hình `pg_path` trong `odoo.conf`.

### 4.3. Chạy nền tảng

```bash
python odoo-bin.py -c odoo.conf -d ttdn_odoo20
```

Mở [http://localhost:8069](http://localhost:8069) và đăng nhập bằng tài khoản quản trị của database mới.

Giao diện MuK và các module phụ thuộc được lấy từ [MuK IT 20.0](https://github.com/muk-it/odoo-modules/tree/974a74e57b678c82d976fa1addc96a7aa5203e54).

## 📝 5. License

© 2024 AIoTLab, Faculty of Information Technology, DaiNam University. All rights reserved.

---
