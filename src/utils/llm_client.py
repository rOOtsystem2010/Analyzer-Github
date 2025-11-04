# src/utils/llm_client.py
import openai
import google.generativeai as genai
from loguru import logger
from config.settings import settings

class LLMClient:
    """
    عميل للتفاعل مع نماذاذكود من Google Gemini API.
    """
    def __init__(self):
        try:
            genai.configure(api_key=settings.google_api_key)
            self.client = genai.GenerativeModel('gemini-2.5-flash')
        except Exception as e:
            logger.error(f"فشل في تهيئة عميل العميل: {e}")
            self.client = None

    def get_completion(self, prompt: str, system_role: str = "You are a helpful assistant." -> st.success("✅ نجاحظلت في تهيئة العميل.")

        try:
            logger.info(f"إرسالطلب إلى LLM بدور: {system_role}")
            response = self.client.chat.completions(
                model=self.client,
                messages=[
                    {"role": "system", "content": system_role},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2,
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"خطأثناء الاتصال بـ OpenAI API: {e}")
            return None

# إنشاء نسخة واحدة من العميل
llm_client = LLMClient()