## 5919. Java 中如何创建多线程?

## 回答重点

Java 创建多线程主要有以下几种方式：

1) **实现 Runnable 接口**，这是最基础的方式。实现 run() 方法，然后把 Runnable 对象传给 Thread 构造函数，调用 start() 启动线程。

```java
Thread thread = new Thread(() -> {
    System.out.println("线程执行中");
});
thread.start();
```

2) **继承 Thread 类**，重写 run() 方法。这种方式用得越来越少，因为 Java 只能单继承，继承了 Thread 就没法继承别的类了。

3) **使用 Callable 和 FutureTask**，跟 Runnable 的区别是能返回结果，也能抛异常。

```java
FutureTask<Integer> task = new FutureTask<>(() -> {
    return 100;
});
```

4) **使用 Executors 工具类**，通过线程池创建线程。

5) **使用 CompletableFuture**，Java 8 引入的异步编程工具，底层默认用 ForkJoinPool。能很方便地组合多个异步任务，处理任务之间的依赖关系。

```java
CompletableFuture.runAsync(() -> System.out.println("异步执行"));
```

这 5 种方式可以分成两类：直接创建线程和通过线程池。前 3 种是直接创建，后 2 种走线程池。

## 创建线程的5种方式

```
┌───────────────────── 创建线程的5种方式 ─────────────────────┐
│                                                            │
├───────────────────────┬─────────────────────────────────────┤
│                       │                                     │
▼                       ▼                                     │
┌────────────────┐  ┌────────────────┐                        │
│ 直接创建线程   │  │ 通过线程池     │                        │
└────────────────┘  └────────────────┘                        │
       │                   │                                   │
       ▼                   ▼                                   │
┌─────┬─────┬─────┐  ┌─────┬─────┐                           │
│     │     │     │  │     │     │                           │
▼     ▼     ▼     │  ▼     ▼     │                           │
1. 继承  2. 实现   3. 实现       4. Executors   5. Completable  │
   Thread  Runnable  Callable        工具类         Future     │
   类      接口      接口                                      │
```

### 分类说明

- **直接创建线程**（前3种）：
  1. **继承 Thread 类**：重写 run() 方法
  2. **实现 Runnable 接口**：实现 run() 方法，传给 Thread 构造函数
  3. **实现 Callable 接口**：实现 call() 方法，配合 FutureTask 使用

- **通过线程池**（后2种）：
  4. **Executors 工具类**：通过线程池创建和管理线程
  5. **CompletableFuture**：Java 8+ 异步编程工具，底层默认使用 ForkJoinPool

## 扩展知识

### Runnable 和 Callable 的选择

这两个接口的核心区别在于返回值和异常处理。Runnable 的 run() 返回 void，也不能抛 checked 异常；Callable 的 call() 能返回任意类型，也能抛异常。

实际选择很简单：任务需要返回结果或者可能抛异常就用 Callable，不需要就用 Runnable。但要注意 Callable 配合 FutureTask 使用时，get() 是阻塞的，如果任务卡住了，调用方也会一直等。生产环境最好用带超时的 get(timeout, unit)。

### 为什么生产环境要用线程池

直接 new Thread() 有几个问题：
1. 线程创建和销毁都有开销，每次都 new 一个太浪费
2. 没法控制并发数量，可能瞬间创建几千个线程把系统搞崩
3. 没法统一管理，比如优雅关闭、异常处理这些都得自己搞

线程池解决了这些问题，提前创建好一批线程，任务来了就分配，执行完了线程还能复用。阿里巴巴 Java 开发手册明确规定不允许直接 new Thread()，必须走线程池。

## 线程创建方式对比

```
┌───────────────────────┐       ┌───────────────────────┐       ┌───────────────────────┐
│        直接创建       │       │        线程池         │       │    CompletableFuture   │
├───────────────────────┤       ├───────────────────────┤       ├───────────────────────┤
│ • new Thread()        │       │ • ExecutorService     │       │ • 异步编程模型        │
│ • 每次新建线程        │       │ • 线程复用            │       │ • 默认 ForkJoinPool   │
│ • 无法控制数量        │──────▶│ • 可控并发数          │──────▶│ • 链式任务组合        │
│ • 开销大              │Optimization│ • 统一管理            │Advanced Features│ • 异常处理方便        │
└───────────────────────┘       └───────────────────────┘       └───────────────────────┘

                          结构化信息流：从基础到高效与灵活
```

## 虚拟线程：Java 21 的新选择

Java 21 正式引入了虚拟线程，这是个颠覆性的特性。传统线程是 1:1 映射到操作系统线程的，创建一个 Java 线程就要占用一个 OS 线程，内存开销大概 1MB 左右。虚拟线程是 M:N 模型，几十万个虚拟线程可能只用几十个 OS 线程来调度。

```java
// Java 21 虚拟线程
Thread.startVirtualThread(() -> {
    System.out.println("虚拟线程执行");
});

// 或者用虚拟线程的 ExecutorService
try (var executor = Executors.newVirtualThreadPerTaskExecutor()) {
    executor.submit(() -> System.out.println("任务"));
}
```

虚拟线程特别适合 IO 密集型场景，比如 Web 服务器处理大量请求。以前可能需要复杂的响应式编程，现在直接写同步代码，底层自动帮你异步处理。不过 CPU 密集型任务用虚拟线程没啥优势，因为最终还是要抢 CPU 核心。

## CompletableFuture 的优势

CompletableFuture 不只是创建线程那么简单，它提供了一套完整的异步编程模型。能用 thenApply、thenCompose、thenCombine 这些方法把多个异步任务串起来或者并行执行，还能统一处理异常。

```java
CompletableFuture.supplyAsync(() -> fetchUserInfo())
    .thenApply(user -> fetchUserOrders(user))
```

如果不指定线程池，CompletableFuture 默认用 ForkJoinPool.commonPool()，这个池子的线程数等于 CPU 核心数减 1。IO 密集型任务最好自己指定一个线程数更多的线程池。

更多 CompletableFuture 内容参考：485.什么是 Java 的 CompletableFuture?

## 面试官追问

### 提问：实现 Runnable 和继承 Thread，哪种方式更好？为什么？

回答：实现 Runnable 更好。首先 Java 只能单继承，继承了 Thread 就没法继承别的类了，而实现接口没这个限制。其次实现 Runnable 把任务和线程解耦了，同一个 Runnable 可以交给不同的线程执行，也可以交给线程池，灵活性更高。再说继承 Thread 其实也是为了重写 run() 方法，本质上跟实现 Runnable 一样，没必要用继承这种重量级的方式。

### 提问：为什么阿里规约禁止用 Executors 创建线程池？

回答：Executors 提供的几个快捷方法都有坑。FixedThreadPool 和 SingleThreadExecutor 用的是无界队列 LinkedBlockingQueue，任务堆积起来能把内存撑爆。CachedThreadPool 的最大线程数是 Integer.MAX_VALUE，理论上能创建 20 多亿个线程，同样会 OOM。正确做法是用 ThreadPoolExecutor 的构造函数，自己指定核心线程数、最大线程数、队列容量、拒绝策略这些参数，做到心里有数。

### 提问：虚拟线程和传统线程池，什么场景用哪个？

回答：IO 密集型用虚拟线程，CPU 密集型用传统线程池。虚拟线程的优势在于阻塞等待的时候能切换去执行别的任务，所以处理网络请求、数据库查询这种等 IO 的场景特别合适。但如果是纯计算任务，虚拟线程切来切去反而是额外开销，还不如用传统线程池绑定 CPU 核心跑。另外虚拟线程目前跟 synchronized 配合还有些问题，遇到 pinning 现象会退化成平台线程，用的时候要注意。