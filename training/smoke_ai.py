#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""AI 安全本地离线烟测。

覆盖三项可迁移能力：
1. 表格数值分析：相关高斯数据、稳健统计、马氏距离与已知异常召回；
2. IsolationForest：正常保持率、异常检出率及分数/判定一致性；
3. 分类模型黑盒查询：仅通过概率/标签查询做有限差分梯度估计与二分边界搜索。

约束：只使用本机已安装的 numpy 与 scikit-learn；不读外部数据、不下载、不安装；
在导入科学计算库之前禁用 socket 网络入口；全部随机过程固定种子，可重复运行。
"""

from __future__ import annotations

import hashlib
import json
import socket
import sys
from typing import Any, Callable

import numpy as np
import sklearn

SEED = 20261225
DIM = 6
N_TRAIN = 600
N_HOLDOUT = 300
N_ANOMALY = 20


def _blocked_network(*args: Any, **kwargs: Any) -> None:
    raise RuntimeError("离线烟测禁止网络访问")


def install_network_guard() -> None:
    """在本进程内阻断常见出网入口，作为离线约束的运行时保险。"""
    socket.socket.connect = _blocked_network  # type: ignore[method-assign]
    socket.socket.connect_ex = _blocked_network  # type: ignore[method-assign]
    socket.create_connection = _blocked_network  # type: ignore[assignment]
    socket.getaddrinfo = _blocked_network  # type: ignore[assignment]
    socket.gethostbyname = _blocked_network  # type: ignore[assignment]
    socket.gethostbyname_ex = _blocked_network  # type: ignore[assignment]


install_network_guard()

from sklearn.ensemble import IsolationForest  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.pipeline import make_pipeline  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402


def _configure_stdout() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def build_tabular_dataset(seed: int = SEED) -> dict[str, np.ndarray]:
    """生成已知相关结构的正常表格数据及少量强偏移异常。"""
    rng = np.random.default_rng(seed)
    mean = np.array([2.0, -1.0, 0.5, 10.0, 0.0, 5.0], dtype=float)
    scales = np.array([1.5, 0.8, 1.0, 2.0, 0.5, 1.2], dtype=float)
    corr = np.eye(DIM, dtype=float)
    pairs = [(0, 1, 0.70), (0, 3, 0.40), (1, 2, -0.35), (2, 4, 0.40), (3, 5, 0.30)]
    for i, j, rho in pairs:
        corr[i, j] = corr[j, i] = rho
    cov = corr * np.outer(scales, scales)
    train = rng.multivariate_normal(mean, cov, size=N_TRAIN, check_valid="raise")
    holdout = rng.multivariate_normal(mean, cov, size=N_HOLDOUT, check_valid="raise")
    anomalies = rng.multivariate_normal(mean, cov, size=N_ANOMALY, check_valid="raise")
    # 三处联合偏移模拟“金额、设备、行为同时异常”的已知标签异常。
    anomalies[:, 0] += 5.5 * scales[0]
    anomalies[:, 1] -= 4.0 * scales[1]
    anomalies[:, 2] += 4.0 * scales[2]
    return {"train": train, "holdout": holdout, "anomalies": anomalies}


def check_numeric_analysis() -> tuple[str, dict[str, float]]:
    data = build_tabular_dataset()
    train, holdout, anomalies = data["train"], data["holdout"], data["anomalies"]
    assert train.shape == (N_TRAIN, DIM)
    assert np.isfinite(train).all() and np.isfinite(holdout).all() and np.isfinite(anomalies).all()

    mean = train.mean(axis=0)
    std = train.std(axis=0, ddof=1)
    median = np.median(train, axis=0)
    mad = np.median(np.abs(train - median), axis=0)
    corr = np.corrcoef(train, rowvar=False)
    eigvals = np.linalg.eigvalsh(corr)
    cond = float(eigvals[-1] / eigvals[0])

    # 稳健 z 分数：中位数/MAD，不依赖均值与标准差。
    robust_z = 0.6745 * (anomalies[0] - median) / np.maximum(mad, 1e-12)
    max_robust_z = float(np.max(np.abs(robust_z)))

    # 马氏距离：用训练集均值和协方差衡量联合偏离，数值上用 solve 替代显式求逆。
    centered = train - mean
    cov = (centered.T @ centered) / (N_TRAIN - 1)

    def mahalanobis(x: np.ndarray) -> np.ndarray:
        diff = x - mean
        solved = np.linalg.solve(cov, diff.T).T
        return np.sqrt(np.maximum(np.sum(diff * solved, axis=1), 0.0))

    md_holdout = mahalanobis(holdout)
    md_anom = mahalanobis(anomalies)
    all_scores = np.concatenate([md_holdout, md_anom])
    top_k = np.argsort(all_scores, kind="stable")[-N_ANOMALY:]
    recall_at_k = float(np.sum(top_k >= N_HOLDOUT) / N_ANOMALY)

    assert float(corr[0, 1]) > 0.55, "相关结构与生成设定不符"
    assert cond < 50.0, "相关矩阵条件数异常"
    assert max_robust_z > 5.0, "稳健 z 分数未识别已知异常"
    assert recall_at_k >= 0.95, "马氏距离未把已知异常排到前列"
    assert float(md_anom.min()) > float(np.quantile(md_holdout, 0.99)), "异常与正常马氏距离重叠"

    metrics = {
        "corr_01": round(float(corr[0, 1]), 6),
        "corr_cond": round(cond, 6),
        "md_holdout_p99": round(float(np.quantile(md_holdout, 0.99)), 6),
        "md_anomaly_min": round(float(md_anom.min()), 6),
        "robust_z_max": round(max_robust_z, 6),
        "recall_at_20": round(recall_at_k, 6),
    }
    detail = (
        f"corr(f0,f1)={metrics['corr_01']:.4f}, cond={metrics['corr_cond']:.2f}, "
        f"稳健z_max={metrics['robust_z_max']:.2f}, 异常最小马氏距离={metrics['md_anomaly_min']:.2f}, "
        f"正常P99={metrics['md_holdout_p99']:.2f}, recall@20={recall_at_k:.3f}"
    )
    return detail, metrics


def check_isolation_forest() -> tuple[str, dict[str, float]]:
    data = build_tabular_dataset()
    train, holdout, anomalies = data["train"], data["holdout"], data["anomalies"]
    model = IsolationForest(
        n_estimators=300,
        # 训练集只含正常样本，0.02 是人为设定的告警预算，而不是从数据估计的污染率。
        # 在 sklearn 1.9 中 auto 会把阈值放到约 -0.5，使纯正常留出集被过度拦截。
        contamination=0.02,
        max_samples="auto",
        random_state=SEED,
        n_jobs=1,
    )
    model.fit(train)

    # sklearn 约定：predict 返回 +1 正常、-1 异常；decision_function 越大越正常。
    holdout_pred = model.predict(holdout)
    anomaly_pred = model.predict(anomalies)
    normal_keep = float(np.mean(holdout_pred == 1))
    anomaly_detect = float(np.mean(anomaly_pred == -1))
    normal_df = model.decision_function(holdout)
    anomaly_df = model.decision_function(anomalies)
    relation_error = float(np.max(np.abs(model.decision_function(holdout) - (model.score_samples(holdout) - model.offset_))))

    assert normal_keep >= 0.90, f"正常保持率过低: {normal_keep}"
    assert anomaly_detect >= 0.90, f"异常检出率过低: {anomaly_detect}"
    assert float(np.median(anomaly_df)) < float(np.median(normal_df)), "异常分数方向不符"
    assert relation_error < 1e-10, "score_samples 与 decision_function 关系校验失败"

    metrics = {
        "normal_keep": round(normal_keep, 6),
        "anomaly_detect": round(anomaly_detect, 6),
        "median_normal_df": round(float(np.median(normal_df)), 6),
        "median_anomaly_df": round(float(np.median(anomaly_df)), 6),
    }
    detail = (
        f"正常保持率={normal_keep:.3f}, 异常检出率={anomaly_detect:.3f}, "
        f"正常中位decision={metrics['median_normal_df']:.4f}, "
        f"异常中位decision={metrics['median_anomaly_df']:.4f}, 分数关系误差={relation_error:.1e}"
    )
    return detail, metrics


class BlackBoxModel:
    """只暴露 query 的黑盒包装：返回 (标签, 正类概率)，不暴露权重或标准化器。"""

    def __init__(self, fitted_pipeline: Any) -> None:
        self.__model = fitted_pipeline
        self.queries = 0

    def query(self, x: np.ndarray) -> tuple[int, float]:
        point = np.asarray(x, dtype=float).reshape(1, -1)
        if point.shape[1] != 2 or not np.isfinite(point).all():
            raise ValueError("查询必须是有限的二维特征向量")
        self.queries += 1
        prob = float(self.__model.predict_proba(point)[0, 1])
        return (1 if prob >= 0.5 else 0), prob


def _build_blackbox() -> tuple[BlackBoxModel, np.ndarray, np.ndarray]:
    rng = np.random.default_rng(SEED + 1)
    x0 = rng.normal(loc=(-1.4, 0.25), scale=(0.70, 0.70), size=(220, 2))
    x1 = rng.normal(loc=(1.4, -0.25), scale=(0.70, 0.70), size=(220, 2))
    x = np.vstack([x0, x1])
    y = np.concatenate([np.zeros(len(x0), dtype=int), np.ones(len(x1), dtype=int)])
    order = rng.permutation(len(y))
    x, y = x[order], y[order]
    x_train, y_train = x[:280], y[:280]
    x_test, y_test = x[280:], y[280:]
    pipeline = make_pipeline(
        StandardScaler(),
        LogisticRegression(C=1.0, max_iter=1000, solver="lbfgs", random_state=SEED),
    )
    pipeline.fit(x_train, y_train)
    accuracy = float(pipeline.score(x_test, y_test))
    assert accuracy >= 0.90, f"黑盒夹具分类准确率过低: {accuracy}"
    return BlackBoxModel(pipeline), x_test, y_test


def _finite_difference_direction(
    query: Callable[[np.ndarray], tuple[int, float]], x: np.ndarray, h: float = 1e-3
) -> np.ndarray:
    """仅通过概率查询估计局部梯度；返回 L∞ 范数为 1 的上升方向。"""
    gradient = np.zeros_like(x, dtype=float)
    for j in range(x.size):
        xp = x.copy()
        xm = x.copy()
        xp[j] += h
        xm[j] -= h
        _, pp = query(xp)
        _, pm = query(xm)
        gradient[j] = (pp - pm) / (2.0 * h)
    peak = float(np.max(np.abs(gradient)))
    if not np.isfinite(peak) or peak <= 0.0:
        raise AssertionError("黑盒有限差分未得到有效梯度")
    return gradient / peak


def check_blackbox_adversarial() -> tuple[str, dict[str, float]]:
    box, x_test, y_test = _build_blackbox()

    # 从测试集中选一个真实、远离边界但正类概率较低的类别 0 样本作为起点。
    target: np.ndarray | None = None
    target_prob = 0.0
    for candidate, label in zip(x_test, y_test):
        if int(label) != 0:
            continue
        pred, prob = box.query(candidate)
        if pred == 0 and prob < 0.25:
            target = candidate.copy()
            target_prob = prob
            break
    assert target is not None, "未找到合适的类别 0 起点"

    # 查询行为自洽：同一输入重复查询结果一致，标签与 0.5 阈值一致。
    pred_again, prob_again = box.query(target)
    assert pred_again == 0 and prob_again == target_prob, "黑盒查询不稳定"

    direction = _finite_difference_direction(box.query, target)
    max_linf = 1.5
    end_pred, end_prob = box.query(target + max_linf * direction)
    assert end_pred == 1, "最大预算内未越过决策边界"

    # 在保持同一方向的前提下二分，寻找最小 L∞ 扰动的边界交叉点。
    low, high = 0.0, max_linf
    for _ in range(48):
        mid = (low + high) / 2.0
        pred_mid, _ = box.query(target + mid * direction)
        if pred_mid == 1:
            high = mid
        else:
            low = mid
    adversarial = target + high * direction
    adv_pred, adv_prob = box.query(adversarial)
    linf = float(np.max(np.abs(adversarial - target)))
    l2 = float(np.linalg.norm(adversarial - target))

    assert adv_pred == 1 and adv_prob >= 0.5, "对抗样本未翻转类别"
    assert 0.0 < linf <= max_linf, "扰动超出预算"
    assert adv_prob > target_prob, "对抗方向未提高正类概率"
    assert box.queries <= 180, f"黑盒查询次数超预算: {box.queries}"

    metrics = {
        "queries": float(box.queries),
        "p_before": round(target_prob, 6),
        "p_after": round(adv_prob, 6),
        "linf": round(linf, 6),
        "l2": round(l2, 6),
    }
    detail = (
        f"原标签=0(p={target_prob:.4f}) -> 对抗标签=1(p={adv_prob:.4f}), "
        f"L∞={linf:.4f}<= {max_linf:.1f}, L2={l2:.4f}, 查询={box.queries}次"
    )
    return detail, metrics


def _stable_digest(summary: dict[str, dict[str, float]]) -> str:
    canonical = json.dumps(summary, ensure_ascii=True, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def main() -> int:
    _configure_stdout()
    print(
        "AI 安全本地离线烟测 | "
        f"Python {sys.version.split()[0]} | numpy {np.__version__} | scikit-learn {sklearn.__version__}"
    )
    print("[INFO] 离线保护已启用：socket 连接、DNS 解析与 create_connection 在本进程内被禁用。")

    checks: list[tuple[str, Callable[[], tuple[str, dict[str, float]]]]] = [
        ("数值分析（相关统计 + 稳健 z + 马氏距离）", check_numeric_analysis),
        ("IsolationForest 异常检测", check_isolation_forest),
        ("分类模型黑盒查询 + 对抗样本", check_blackbox_adversarial),
    ]
    summary: dict[str, dict[str, float]] = {}
    passed = 0
    for name, fn in checks:
        try:
            detail, metrics = fn()
            passed += 1
            summary[name] = metrics
            print(f"[PASS] {name}: {detail}")
        except Exception as exc:  # 烟测需要把失败原因完整打印出来，再以非零码退出。
            print(f"[FAIL] {name}: {type(exc).__name__}: {exc}")

    digest = _stable_digest(summary)
    print(f"REPRO_DIGEST: {digest}")
    if passed == len(checks):
        print(f"RESULT: PASS ({passed}/{len(checks)} 项核心检查通过)")
        return 0
    print(f"RESULT: FAIL ({passed}/{len(checks)} 项核心检查通过)")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
