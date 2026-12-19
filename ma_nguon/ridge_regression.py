"""Thành viên 3: chọn alpha bằng CV trong train, giữ test để đánh giá."""
from cau_hinh import OUTPUT
from so_sanh_mo_hinh import train

if __name__ == '__main__':
    train(['Ridge Regression'], output=OUTPUT / 'thu_rieng' / 'ridge_regression')
