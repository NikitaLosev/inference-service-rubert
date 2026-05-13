import os
import statistics
import time
from concurrent.futures import ThreadPoolExecutor

import matplotlib.pyplot as plt
import requests
import seaborn as sns

URL = "http://localhost:6767/embed"
N_REQUESTS = 200
CONCURRENCY = 10
TEXT = "пример текста для замера эмбеддингов"


def one_request(_):
    t0 = time.perf_counter()
    r = requests.post(URL, json={"text": TEXT})
    total_ms = (time.perf_counter() - t0) * 1000
    inference_ms = r.json()["inference_ms"]
    return total_ms, inference_ms


def main():
    os.makedirs("metrics", exist_ok=True)

    wall_start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=CONCURRENCY) as ex:
        results = list(ex.map(one_request, range(N_REQUESTS)))
    wall_time = time.perf_counter() - wall_start

    totals = [t for t, _ in results]
    infers = [i for _, i in results]

    p50 = statistics.median(totals)
    p95 = statistics.quantiles(totals, n=20)[18]
    mean_infer = statistics.mean(infers)
    rps = N_REQUESTS / wall_time

    print(f"Запросов:           {N_REQUESTS}")
    print(f"Параллельно:        {CONCURRENCY}")
    print(f"Общее время:        {wall_time:.2f} с")
    print(f"Запросов в секунду: {rps:.1f}")
    print(f"Задержка P50:       {p50:.1f} мс")
    print(f"Задержка P95:       {p95:.1f} мс")
    print(f"Среднее время модели: {mean_infer:.1f} мс")

    sns.set_theme()

    plt.figure()
    sns.histplot(totals, bins=30)
    plt.axvline(p95, color="red", linestyle="--", label=f"P95 = {p95:.0f} мс")
    plt.xlabel("Задержка, мс")
    plt.ylabel("Количество запросов")
    plt.title("Задержка полного запроса")
    plt.legend()
    plt.savefig("metrics/latency.png", dpi=120, bbox_inches="tight")
    plt.close()

    plt.figure()
    sns.histplot(infers, bins=30, color="orange")
    plt.xlabel("Время работы модели, мс")
    plt.ylabel("Количество запросов")
    plt.title("Чистое время работы модели")
    plt.savefig("metrics/inference.png", dpi=120, bbox_inches="tight")
    plt.close()

    plt.figure()
    sns.scatterplot(x=infers, y=totals, alpha=0.5)
    lim = max(totals)
    plt.plot([0, lim], [0, lim], color="gray", linestyle=":")
    plt.xlabel("Время работы модели, мс")
    plt.ylabel("Полное время запроса, мс")
    plt.title("Время модели и полное время запроса")
    plt.savefig("metrics/inference_vs_total.png", dpi=120, bbox_inches="tight")
    plt.close()


if __name__ == "__main__":
    main()
