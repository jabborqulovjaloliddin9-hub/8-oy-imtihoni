from rest_framework.views import exception_handler

def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)
    
    if response is not None and isinstance(response.data, dict):
        detail = response.data.get('detail')
        code = response.data.get('code')
        
        if detail == "Given token not valid for any token type" or code == "token_not_valid":
            response.data = {
                "detail": "Taqdim etilgan token yaroqsiz yoki muddati tugagan."
            }
                            
        elif detail == "No active account found with the given credentials":
            response.data = {
                "detail": "Kiritilgan ma'lumotlarga ega faol foydalanuvchi topilmadi (foydalanuvchi nomi yoki parol noto'g'ri)."
            }
            
        elif detail == "No Account matches the given query.":
            response.data = {
                "detail": "So'ralgan hisob (hamyon) topilmadi yoki sizga tegishli emas."
            }
            
        elif detail == "No Category matches the given query.":
            response.data = {
                "detail": "So'ralgan toifa topilmadi yoki sizga tegishli emas."
            }
            
        elif detail == "No Transaction matches the given query.":
            response.data = {
                "detail": "So'ralgan tranzaksiya topilmadi yoki sizga tegishli emas."
            }
            
        elif detail == "No Transfer matches the given query.":
            response.data = {
                "detail": "So'ralgan pul o'tkazmasi topilmadi yoki sizga tegishli emas."
            }
            
        elif detail == "Not found.":
            response.data = {
                "detail": "Ma'lumot topilmadi."
            }

    return response