"""Thành viên 3: chạy riêng hồi quy tuyến tính trên cùng dữ liệu."""
from cau_hinh import OUTPUT
from so_sanh_mo_hinh import train

if __name__ == '__main__':
    train(['Linear Regression'], output=OUTPUT / 'thu_rieng' / 'linear_regression')
