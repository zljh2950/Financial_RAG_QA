import re
import json
import logging

logging.basicConfig(level=logging.INFO)

def extract_json_from_llm(llm_output):
    """
    大模型输出格式不稳定，使用正则强行提取合法 JSON
    """
    try:
        # 尝试直接解析
        return json.loads(llm_output)
    except json.JSONDecodeError:
        logging.warning("模型输出非标准JSON，启动正则兜底清洗...")
        
        # 正则匹配大括号内的内容（处理诸如 ```json ... ``` 的废话）
        match = re.search(r'\{.*\}', llm_output, re.DOTALL)
        if match:
            clean_json_str = match.group(0)
            try:
                return json.loads(clean_json_str)
            except Exception as e:
                logging.error(f"正则提取后解析仍失败: {e}")
                return None
        else:
            logging.error("未在模型输出中找到 JSON 结构")
            return None

def generate_prompt(user_query, context):
    """
    构造带有 Few-shot 和格式约束的 Prompt
    """
    prompt = f"""
    你是一个严谨的金融助手。请严格根据以下参考资料回答问题。
    如果资料中没有答案，请直接回复“根据现有资料无法回答”。
    
    【参考资料】：
    {context}
    
    【输出格式约束】：
    必须输出合法的 JSON 格式，包含两个字段：
    - "answer": 你的回答内容
    - "source": 引用的资料出处
    
    【用户问题】：
    {user_query}
    
    【输出】：
    """
    return prompt

if __name__ == "__main__":
    # 模拟大模型不听话，输出了带 Markdown 符号的脏 JSON
    mock_llm_output = "好的，为您解答。\n```json\n{\n  \"answer\": \"该企业目前经营正常\",\n  \"source\": \"2023年年报\"\n}\n```\n希望有帮助！"
    
    result = extract_json_from_llm(mock_llm_output)
    print(f"最终解析结果: {result}")
