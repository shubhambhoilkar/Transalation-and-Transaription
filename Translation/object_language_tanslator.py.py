from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any
from openai import OpenAI

# Initialize FastAPI
app = FastAPI(title="Language Translation API", version="1.0")

# Configure OpenAI client
client = OpenAI(api_key="OPENAI_KEY")

# Request model
class OutputLang(BaseModel):
    langName: str
    langCode: str

class TranslationRequest(BaseModel):
    inputLang: str
    outputLang: List[OutputLang]
    data: Dict[str, Any]

def isNumber(num):
    try:
        if isinstance(float(num), float):
            return True
        else:
            return False
    except:
        return False

def is_translatable(value: Any) -> bool:
    if value is None:
        return False
    if isNumber(value):
        return False
    if isinstance(value, str):
        return True
    return False

# Synchronous function for translation
def translate_text(text: str, language: str):
    messages = [
        {
            "role": "system",
            "content": f"""You are a translation assistant. 
                    Translate the given English text into {language} language correctly without changing the core meaning.
                    """
        },
        {
            "role": "user",
            "content": text
        }
    ]
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            temperature=0.2
        )
        print(response.choices[0].message.content.strip())
        return response.choices[0].message.content.strip()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Translation error: {str(e)}")

def translate_data(data: dict, output_lang: str) -> dict:
        output = {}
        for key, value in data.items():
            if isinstance(value, list):
                output[key]=[]
                for item in value:
                    x=translate_data(item, output_lang)
                    output[key].append(x)
            elif isinstance(value, dict):
                output[key]=translate_data(value, output_lang)
            elif is_translatable(value):
                output[key] = translate_text(value, output_lang)
            else:
                output[key] = value
        return output

@app.post("/translate")
def translate(req: TranslationRequest):
    results = {}
    langs = req.outputLang
    data = req.data
    if isinstance(data, dict) and langs is not None:
        for langObj in langs:
            langName = langObj.langName
            langCode = langObj.langCode
            translated_data = translate_data(data, langName)
            results[langCode] = translated_data
    return results