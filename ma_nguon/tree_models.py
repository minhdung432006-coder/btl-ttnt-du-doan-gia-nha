"""Thành viên 4: dùng hai mô hình cây với cùng dữ liệu của cả nhóm."""
from cau_hinh import OUTPUT
from so_sanh_mo_hinh import train

if __name__ == '__main__':
    train(['Decision Tree', 'Random Forest'], output=OUTPUT / 'thu_rieng' / 'tree_models')
