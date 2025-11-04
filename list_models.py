# list_models.py
import google.generativeai as genai
from dotenv import load_dotenv
import os

# تحميل متغيرات البيئة
load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    print("[خطأ] لم يتم العثور على GOOGLE_API_KEY في ملف .env")
else:
    try:
        print("جاري تهيئة عميل Gemini...")
        genai.configure(api_key=api_key)
        
        print("جاري جلب قائمة النماذج المتاحة...")
        models = genai.list_models()
        
        print("\n--- النماذج المتاحة ---")
        for model in models:
            # طباعة اسم النموذج وطرق الدعم التي يدعمها
            print(f"اسم النموذج: {model.name.replace('models/', '')} | الدعم: {model.supported_generation_methods}")
        print("-----------------------\n")

    except Exception as e:
        print(f"حدث خطأ: {e}")
