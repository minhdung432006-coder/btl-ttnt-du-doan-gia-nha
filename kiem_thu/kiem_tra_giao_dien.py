"""Kiểm tra ba trang và các thao tác bằng Streamlit AppTest."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'ma_nguon'))

from streamlit.testing.v1 import AppTest

from cau_hinh import MODELS, SOURCE_DIR


def require_no_exception(app):
    if app.exception:
        raise AssertionError(app.exception[0].message)


def number(app, label):
    return next(item for item in app.number_input if item.label == label)


def main():
    app = AppTest.from_file(str(SOURCE_DIR / 'app.py'), default_timeout=30).run()
    require_no_exception(app)
    for name in MODELS:
        app.selectbox[0].set_value(name)
        app.button[0].click().run()
        require_no_exception(app)
        assert app.success and not app.error, name
        assert app.metric[0].label == 'GIÁ NHÀ DỰ ĐOÁN'
    number(app, 'Năm xây dựng').set_value(2008)
    number(app, 'Năm cải tạo').set_value(2005)
    app.button[0].click().run()
    require_no_exception(app)
    assert app.error and 'Năm xây dựng' in app.error[0].value
    number(app, 'Năm xây dựng').set_value(2000)
    number(app, 'Số phòng ngủ').set_value(8)
    number(app, 'Tổng số phòng').set_value(6)
    app.button[0].click().run()
    require_no_exception(app)
    assert app.error and 'Số phòng ngủ' in app.error[0].value
    app.sidebar.radio[0].set_value('So sánh mô hình').run()
    require_no_exception(app)
    assert len(app.dataframe[0].value) == 4
    assert app.success and 'Random Forest' in app.success[0].value
    for name in MODELS:
        app.selectbox[0].set_value(name).run()
        require_no_exception(app)
    app.sidebar.radio[0].set_value('Thông tin hệ thống').run()
    require_no_exception(app)
    assert [metric.value for metric in app.metric] == ['2930', '2344', '586']
    assert not app.dataframe[0].value.isna().any().any()
    print('PASS: dự đoán bằng 4 mô hình, 2 ràng buộc nhập liệu, bảng so sánh, 4 biểu đồ và trang thông tin.')


if __name__ == '__main__':
    main()
