import jieba
import jieba.analyse
import pandas as pd
from collections import Counter
import re


def process_excel_text(input_file, output_file, text_column='文本列名'):

    # 1. 读取Excel文件
    df = pd.read_excel(input_file)

    # 2. 创建新列存储结果
    keywords_list = []
    freq_words_list = []

    # 3. 停用词列表（可自定义添加）
    stopwords = set()

    # 4. 处理每一行文本
    for text in df[text_column].astype(str):
        # 方法A：使用TF-IDF提取关键词（更准确）
        keywords = jieba.analyse.extract_tags(
            text,
            topK=10,  # 提取前10个关键词
            withWeight=False  # 不显示权重
        )
        keywords_str = ' '.join(keywords)

        # 方法B：提取高频词
        # 分词
        words = jieba.lcut(text)
        # 去除停用词和标点
        words_clean = [
            word for word in words
            if word not in stopwords
               and len(word) > 1  # 只保留长度大于1的词
               and not re.match(r'^\W+$', word)  # 去除纯标点
        ]

        # 统计词频
        word_counts = Counter(words_clean)
        # 获取前20个高频词
        top_words = [word for word, count in word_counts.most_common(20)]
        freq_str = ' '.join(top_words)

        keywords_list.append(keywords_str)
        freq_words_list.append(freq_str)

    # 5. 添加到DataFrame
    df['关键词'] = keywords_list
    df['高频词'] = freq_words_list

    # 6. 保存结果
    df.to_excel(output_file, index=False)
    print(f"处理完成！结果已保存到: {output_file}")

    return df


# 使用示例
if __name__ == "__main__":
    # 基本用法
    process_excel_text(
        input_file='input.xlsx',
        output_file='output.xlsx',
        text_column='content'  # 替换为你的文本列名
    )