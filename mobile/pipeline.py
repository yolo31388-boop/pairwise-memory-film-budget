"""MAE 批量计算管线。

对外契约（见 bench/probe.py 与 tests/test_objectives.py）：

- 输入：每项为 ``{"values": [float, ...]}``
- 输出：每项为 ``{"value": round(sum(values) / len(values), 2)}``
- ``prepare`` / ``reset`` 不持有跨批次状态：同一输入在任何调用顺序下结果一致。
"""


def prepare(items):
    """预检输入，不做任何缓存，保证 process 的内存峰值可预测。

    只做轻量的结构校验；任何缓存都会抬高 tracemalloc 口径下的峰值，
    而该工作负载的 P50 预算足以覆盖逐项计算。
    """
    if items is None:
        raise TypeError("items must be an iterable")
    return len(items)


def process(batch, options=None):
    """逐项计算平均值，返回与输入等长的新列表，不修改输入。"""
    if batch is None:
        raise TypeError("batch must be an iterable")

    values_of = dict.get
    out = []
    append = out.append
    for item in batch:
        values = values_of(item, "values")
        if not values:
            append({"value": 0.0})
            continue
        append({"value": round(sum(values) / len(values), 2)})
    return out


def reset():
    """无跨批次状态，显式空实现以满足契约。"""
    return None
