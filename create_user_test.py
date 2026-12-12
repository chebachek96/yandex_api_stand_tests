import sender_stand_request
import data


# Копируем исходное тело запроса и меняем имя.
def get_user_body(first_name):
    current_body = data.user_body.copy()
    current_body["firstName"] = first_name
    return current_body


# Общая функция для позитивных проверок.
def positive_assert(first_name):
    user_body = get_user_body(first_name)
    user_response = sender_stand_request.post_new_user(user_body)
    assert user_response.status_code == 201
    assert user_response.json()["authToken"] != ""

    # Проверяем, что пользователь сохранён в таблице ровно один раз.
    users_table_response = sender_stand_request.get_users_table()
    str_user = (user_body["firstName"] + "," + user_body["phone"] + ","
                + user_body["address"] + ",,," + user_response.json()["authToken"])
    assert users_table_response.text.count(str_user) == 1


# Общая функция для проверки недопустимых символов и длины имени.
def negative_assert_symbol(first_name):
    user_body = get_user_body(first_name)
    response = sender_stand_request.post_new_user(user_body)
    assert response.status_code == 400
    assert response.json()["code"] == 400
    assert response.json()["message"] == ("Имя пользователя введено некорректно. "
        "Имя может содержать только русские или латинские буквы, "
        "длина должна быть не менее 2 и не более 15 символов")


# Проверка отсутствующего или пустого имени.
def negative_assert_no_first_name(user_body):
    response = sender_stand_request.post_new_user(user_body)
    assert response.status_code == 400
    assert response.json()["code"] == 400
    assert response.json()["message"] == "Не все необходимые параметры были переданы"


# ТК-1. Имя из двух символов.
def test_create_user_2_letter_in_first_name_get_success_response():
    positive_assert("Aa")


# ТК-2. Имя из 15 символов.
def test_create_user_15_letter_in_first_name_get_success_response():
    positive_assert("Ааааааааааааааа")


# ТК-3. Имя из одного символа.
def test_create_user_1_letter_in_first_name_get_error_response():
    negative_assert_symbol("A")


# ТК-4. Имя из 16 символов.
def test_create_user_16_letter_in_first_name_get_error_response():
    negative_assert_symbol("Аааааааааааааааa")


# ТК-5. Латинские буквы.
def test_create_user_english_letter_in_first_name_get_success_response():
    positive_assert("QWErty")


# ТК-6. Русские буквы.
def test_create_user_russian_letter_in_first_name_get_success_response():
    positive_assert("Мария")


# ТК-7. Пробелы.
def test_create_user_has_space_in_first_name_get_error_response():
    negative_assert_symbol("Человек и КО")


# ТК-8. Спецсимволы.
def test_create_user_has_special_symbol_in_first_name_get_error_response():
    negative_assert_symbol("№%@")


# ТК-9. Цифры в строке.
def test_create_user_has_number_in_first_name_get_error_response():
    negative_assert_symbol("123")


# ТК-10. Параметр отсутствует.
def test_create_user_no_first_name_get_error_response():
    user_body = data.user_body.copy()
    user_body.pop("firstName")
    negative_assert_no_first_name(user_body)


# ТК-11. Пустая строка.
def test_create_user_empty_first_name_get_error_response():
    user_body = get_user_body("")
    negative_assert_no_first_name(user_body)


# ТК-12. Числовой тип вместо строки.
def test_create_user_number_type_first_name_get_error_response():
    user_body = get_user_body(12)
    response = sender_stand_request.post_new_user(user_body)
    assert response.status_code == 400
