import random
import math
from dataclasses import dataclass

@dataclass
class ProcessParams:
    pid: int
    cpu_mu: float
    cpu_sigma: float
    io_mu: float
    io_sigma: float

@dataclass
class ProcessStats:
    total_waiting: float = 0.0
    total_turnaround: float = 0.0
    burst_count: int = 0

def get_time(mu, sigma):
    # нормальное распределение
    val = random.gauss(mu, sigma)
    return max(val, 0.01)  # Время не может быть нулевым или отрицательным

def run_simulation(params, iterations, policy="FIFO"):
    random.seed(100) # Одинаковые данные для обоих алгоритмов
    n = len(params)
    stats = [ProcessStats() for _ in range(n)]
    
    current_time = 0.0
    cpu_busy_time = 0.0
    completed_bursts = 0
    
    # Список будущих событий (когда процесс освободится от I/O)
    # Формат- [время готовности, pid, длительность работы на CPU]
    events = []
    for p in params:
        burst = get_time(p.cpu_mu, p.cpu_sigma)
        events.append([0.0, p.pid, burst])
    
    ready_queue = [] # Очередь процессов, готовых занять CPU

    while completed_bursts < iterations:
        events.sort() # Сортируем по времени наступления события
        
        # Переносим все процессы, ставшие готовыми к текущему моменту, в очередь
        while events and events[0][0] <= current_time:
            ready_time, pid, burst = events.pop(0)
            ready_queue.append((pid, ready_time, burst))
            
        if not ready_queue:
            if events:
                current_time = events[0][0] # Проц спит до прихода ближайшего процесса
                continue
            else: break

        # ВЫБОР ПРОЦЕССА ПО АЛГОРИТМУ
        if policy == "FIFO":
            idx = 0
        else: # SJF
            # Выбираем тот, у которого CPU burst самый короткий
            idx = min(range(len(ready_queue)), key=lambda i: ready_queue[i][2])
        
        pid, arrival_time, cpu_burst = ready_queue.pop(idx)

        # Считаем статистику
        wait_time = current_time - arrival_time
        stats[pid].total_waiting += wait_time
        stats[pid].total_turnaround += (wait_time + cpu_burst)
        stats[pid].burst_count += 1
        
        # Работа на CPU
        current_time += cpu_burst
        cpu_busy_time += cpu_burst
        completed_bursts += 1
        
        # Имитируем ввод-вывод и планируем следующий возврат процесса
        io_duration = get_time(params[pid].io_mu, params[pid].io_sigma)
        next_ready = current_time + io_duration
        next_cpu_burst = get_time(params[pid].cpu_mu, params[pid].cpu_sigma)
        events.append([next_ready, pid, next_cpu_burst])

    utilization = (cpu_busy_time / current_time) * 100
    return stats, utilization

def main():
    print("Моделирование планировщиков SJF и FIFO")
    
    n = int(input("Введите кол-во процессов: "))
    iters = int(input("Введите кол-во итераций: "))
    
    processes = []
    for i in range(n):
        print(f"\nПараметры процесса ID:{i}")
        c_mu = float(input("  Мат. ожидание CPU: "))
        c_si = float(input("  СКО CPU: "))
        i_mu = float(input("  Мат. ожидание I/O: "))
        i_si = float(input("  СКО I/O: "))
        processes.append(ProcessParams(i, c_mu, c_si, i_mu, i_si))

    for alg in ["FIFO", "SJF"]:
        print(f"\n>>> Результаты алгоритма {alg}:")
        results, cpu_util = run_simulation(processes, iters, alg)
        
        print(f"Загрузка CPU: {cpu_util:.2f}%")
        print(f"{'PID':<5} | {'Ср. время выполнения':<20} | {'Ср. время ожидания':<20}")
        print("-" * 55)
        
        for i, s in enumerate(results):
            avg_turn = s.total_turnaround / s.burst_count if s.burst_count > 0 else 0
            avg_wait = s.total_waiting / s.burst_count if s.burst_count > 0 else 0
            print(f"{i:<5} | {avg_turn:<20.4f} | {avg_wait:<20.4f}")

if __name__ == "__main__":
    main()
