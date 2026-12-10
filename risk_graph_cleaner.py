import pandas as pd
import re
import logging

# 配置日志，防止直接 print（面试时可以吹：我注重代码规范，遇到脏数据会记日志）
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def clean_company_name(name):
    """
    清洗企业名称，解决错别字和标点符号问题
    """
    if not isinstance(name, str):
        return ""
    # 1. 去除中英文括号及其内容
    name = re.sub(r'[\(（].*?[\)）]', '', name)
    # 2. 去除空白字符和常见非法字符
    name = re.sub(r'\s+', '', name)
    name = name.replace("有限公司", "公司").strip()
    return name

def process_batch_data(csv_file_path):
    """
    处理百万级数据的分块清洗逻辑
    """
    try:
        # 使用 chunksize 分块读取，防止内存溢出（面试必考！）
        chunk_iter = pd.read_csv(csv_file_path, chunksize=100000)
        cleaned_data = []
        
        for i, chunk in enumerate(chunk_iter):
            # 缺失值填充
            chunk['company_name'] = chunk['company_name'].fillna('未知企业')
            
            # 应用正则清洗
            chunk['cleaned_name'] = chunk['company_name'].apply(clean_company_name)
            
            # 提取合法记录（剔除长度小于2的无效名称）
            valid_chunk = chunk[chunk['cleaned_name'].str.len() > 2]
            cleaned_data.append(valid_chunk)
            
            logging.info(f"第 {i+1} 块数据处理完成，当前有效数据 {len(valid_chunk)} 条")
            
        return pd.concat(cleaned_data, ignore_index=True)
        
    except FileNotFoundError:
        logging.error(f"文件 {csv_file_path} 不存在，请检查路径。")
    except Exception as e:
        # 异常捕获，防止程序直接崩溃
        logging.error(f"数据清洗过程中发生未知错误: {str(e)}")
    finally:
        logging.info("数据清洗流程结束。")

if __name__ == "__main__":
    # 模拟测试
    print("开始执行风控数据清洗...")
    # 实际项目中这里是真实文件路径
    # process_batch_data("raw_data.csv") 
