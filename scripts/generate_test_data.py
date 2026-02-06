"""
测试数据生成脚本

从 Excel 源文件解析 FAQ，生成 RAGAS 测试所需的数据
"""
import json
from pathlib import Path
from openpyxl import load_workbook


def parse_excel(file_path: str) -> list[dict]:
    """解析 Excel 文件"""
    wb = load_workbook(file_path, read_only=True, data_only=True)
    ws = wb.active
    
    # 获取表头
    headers = []
    for cell in ws[1]:
        if cell.value:
            headers.append(str(cell.value).strip().lower())
        else:
            headers.append(f"col_{len(headers)}")
    
    print(f"Headers: {headers}")
    print(f"Total rows: {ws.max_row}")
    
    # 解析数据
    faqs = []
    for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=1):
        row_dict = dict(zip(headers, row))
        
        # 尝试提取问题和答案
        question = None
        answer = None
        
        for key in ["问题", "question", "q", "标题"]:
            if key in row_dict and row_dict[key]:
                question = str(row_dict[key]).strip()
                break
        
        for key in ["答案", "answer", "a", "回答", "内容"]:
            if key in row_dict and row_dict[key]:
                answer = str(row_dict[key]).strip()
                break
        
        if question and answer:
            faqs.append({
                "id": f"faq_{row_idx:03d}",
                "question": question,
                "answer": answer,
            })
    
    wb.close()
    return faqs


def generate_test_data(faqs: list[dict], output_path: str):
    """生成测试数据文件"""
    # 生成 RAGAS 测试数据格式
    test_data = {
        "metadata": {
            "source": "resource/kb01/faqs记录.xlsx",
            "total_faqs": len(faqs),
        },
        "faqs": faqs,
        "test_cases": []
    }
    
    # 为每个 FAQ 生成测试用例
    for faq in faqs:
        test_case = {
            "id": faq["id"],
            "question": faq["question"],
            "ground_truth": faq["answer"],
            "generated_question": None,  # 由 LLM 生成
            "contexts": [],  # 由 RAGFlow 返回
            "answer": None,  # 由 RAGFlow 返回
        }
        test_data["test_cases"].append(test_case)
    
    # 保存到文件
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(test_data, f, ensure_ascii=False, indent=2)
    
    print(f"Test data saved to: {output_path}")
    return test_data


if __name__ == "__main__":
    excel_path = "resource/kb01/faqs记录.xlsx"
    output_path = "tests/data/test_faqs.json"
    
    print("Parsing Excel file...")
    faqs = parse_excel(excel_path)
    print(f"Found {len(faqs)} FAQs")
    
    print("\nSample FAQs:")
    for faq in faqs[:3]:
        print(f"  - {faq['id']}: {faq['question'][:50]}...")
    
    print("\nGenerating test data...")
    test_data = generate_test_data(faqs, output_path)
    print(f"Generated {len(test_data['test_cases'])} test cases")
