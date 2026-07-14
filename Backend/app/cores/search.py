from fuzzywuzzy import fuzz
import jieba


def keywords_search(regulations, keywords, threshold=80):
    """
    返回匹配结果列表，格式为：
    [
        [sentence, [(start1, end1), (start2, end2), ...]],
        ...
    ]
    其中 (start, end) 是关键词在 sentence 中的字符索引（左闭右开）
    """
    results = []

    for reg in regulations:
        matched_spans = []
        has_match = False

        for kw in keywords:
            # 判断是否匹配
            if fuzz.partial_ratio(kw, reg) >= threshold:
                # 在句子中查找所有出现位置（支持多次出现）
                start = 0
                while True:
                    pos = reg.find(kw, start)
                    if pos == -1:
                        break
                    matched_spans.append((pos, pos + len(kw)))
                    start = pos + 1  # 允许重叠（如“aaa”中找“aa”）
                    has_match = True

        if has_match:
            # 去重并排序（按出现位置）
            matched_spans = sorted(set(matched_spans))
            results.append([reg, matched_spans])

    return results


def extract_keywords_from_query(query: str) -> list[str]:
    # 使用搜索引擎模式，适合搜索场景
    keywords = jieba.lcut_for_search(query)
    # 过滤单字（但保留所有有效关键词）
    keywords = [kw for kw in keywords if len(kw) >= 1]  # 只过滤空字符串
    return keywords


def sentence_search(regulations, sentence, threshold=80):
    """
    返回匹配结果列表，格式为：
    [
        [sentence, [(start1, end1), (start2, end2), ...]],
        ...
    ]
    其中 (start, end) 是关键词在 sentence 中的字符索引（左闭右开）
    """
    keywords = extract_keywords_from_query(sentence)

    return keywords_search(regulations, keywords, threshold)
