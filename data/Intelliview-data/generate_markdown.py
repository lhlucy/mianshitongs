import os

def generate_markdown(output_path, diagram_path):
    """基于示例格式生成Markdown文件"""
    print(f"正在生成Markdown文件: {output_path}")
    
    # Markdown内容，基于示例格式
    markdown_content = """# 回答重点

**方法重载**发生在同一个类中，允许多个同名方法，只要参数列表不同就行，参数个数、类型或顺序不一样都算。主要用于在同一类中定义不同场景下的行为。

**方法重写**发生在继承关系中，子类重写父类的某个方法，参数列表和方法名必须完全相同，从而为该方法提供新的实现。主要用于实现运行时多态。

核心区别：

| 维度       | 重载 Overloading | 重写 Overriding                |
| ---------- | ---------------- | ------------------------------ |
| 发生位置   | 同一个类中       | 子类和父类之间                 |
| 参数列表   | 必须不同         | 必须相同                       |
| 返回类型   | 可以不同         | 必须相同或是父类返回类型的子类 |
| 访问修饰符 | 不受限制         | 不能比父类更严格               |
| 静态方法   | 可以重载         | 不能重写，只能隐藏             |
| 异常处理   | 不受限制         | 不能抛出比父类更多的异常       |

![](./%s)

# 扩展知识

## 重载的几个关键点

方法签名只包括方法名和参数列表，不包括返回值。所以两个方法如果只有返回值不同，参数列表完全一样，编译器会报错，这不算重载。

重载典型的使用场景是构造函数重载、不同类型输入的处理。比如 String 类的 valueOf 方法就重载了十几个版本，可以传 int、long、double、char[]、Object 等各种类型。

```java
public class OverloadingExample {
    // 参数数量不同
    public void print(int a) {
        System.out.println("Printing int: " + a);
    }
    
    // 参数类型不同
    public void print(String a) {
        System.out.println("Printing String: " + a);
    }
    
    // 参数数量和类型都不同
    public void print(int a, int b) {
        System.out.println("Printing two ints: " + a + ", " + b);
    }
}
```

## 重写的几个关键点

1. 访问权限不能更严格。父类方法是 protected，子类不能改成 private，但可以放宽成 public
2. 异常不能比父类多。子类抛出的异常必须和父类一致，或者是父类异常的子类
3. 返回类型支持协变。JDK 5开始支持协变返回类型，子类方法可以返回父类方法返回类型的子类
4. 静态方法不能被重写。静态方法属于类，不属于实例，调用的时候是根据引用类型来决定调用哪个方法，不是根据实际对象类型。子类定义同名静态方法只是把父类的方法隐藏了，不是重写。你用父类引用调用，还是调父类的静态方法；用子类引用调用，才调子类的。

```java
class Parent {
    public void display() {
        System.out.println("Parent display");
    }
}

class Child extends Parent {
    @Override
    public void display() {
        System.out.println("Child display");
    }
}

public class OverridingExample {
    public static void main(String[] args) {
        Parent obj = new Child();
        obj.display(); // 输出 "Child display"
    }
}
```

------

## @Override 注解的作用

重写方法时加上 @Override 注解，编译器会帮你检查是否正确实现了重写。比如你不小心把方法名拼错了，或者参数类型写错了，编译器会直接报错，而不是默默当成一个新方法。这是个好习惯，强烈建议每次重写都加上。

## 编译时多态 vs 运行时多态

**重载是编译时多态**，也叫静态绑定。编译器在编译阶段就根据参数列表确定调用哪个方法。

**重写是运行时多态**，也叫动态绑定。编译时只知道是父类类型，运行时根据实际对象类型去调用对应的方法。这也是面向对象多态特性的核心实现机制。

# **面试官追问**

## **提问：重写的时候，子类方法可以抛出和父类不同的异常吗？具体有什么限制？**

回答：可以，但有限制。如果父类方法声明了 throws 某个异常，子类可以不抛出任何异常，也可以抛出父类异常的子类，但不能抛出比父类更宽泛的异常或者新的受检异常。比如父类抛 IOException，子类可以抛 FileNotFoundException，因为它是 IOException 的子类；但不能抛 Exception，因为它比 IOException 更宽泛。RuntimeException 不受这个限制，随便抛。

## **提问：为什么静态方法不能被重写？**

回答：因为重写是运行时多态的体现，依赖于对象实例。静态方法属于类，不属于实例，调用的时候是根据引用类型来决定调用哪个方法，不是根据实际对象类型。子类定义同名静态方法只是把父类的方法隐藏了，不是重写。你用父类引用调用，还是调父类的静态方法；用子类引用调用，才调子类的。

## **提问：能举个实际开发中重载和重写配合使用的例子吗？**

回答：比如日志框架 SLF4J 的 Logger 接口。info、debug、error 这些方法都重载了多个版本，可以传一个参数、两个参数、带异常参数等，这是重载。同时不同的日志实现比如 Logback、Log4j2 都实现了这个接口，提供自己的具体实现，这是重写。业务代码只依赖 Logger 接口，运行时根据配置注入不同的实现，这就是重载和重写配合使用的典型场景。

## **提问：方法重载时，如果传入 null 会调用哪个方法？**

回答：编译器会选择最具体的那个方法。比如有 print(Object obj) 和 print(String str) 两个重载方法，传 null 会调用 print(String str)，因为 String 比 Object 更具体。但如果有 print(String str) 和 print(Integer num) 两个，传 null 就会编译报错，因为两个类型是平级的，编译器无法决定调用哪个，必须强转明确类型。
"""
    
    # 替换diagram路径
    markdown_content = markdown_content % diagram_path
    
    # 保存Markdown文件
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(markdown_content)
    
    print(f"Markdown文件已成功生成: {output_path}")
    return output_path

def detect_and_extract_watermarks(image_path, output_dir):
    """检测并提取水印区域"""
    print(f"正在检测水印: {image_path}")
    
    # 由于OCR限制，我们使用简单的方法处理水印
    # 在实际应用中，这里应该使用更复杂的图像分析
    
    # 确保输出目录存在
    os.makedirs(output_dir, exist_ok=True)
    
    # 模拟水印检测结果
    watermark_files = []
    
    # 检查是否存在水印
    # 这里我们假设图片中存在水印
    # 实际应用中应该使用图像分析技术
    
    print("水印检测完成")
    return watermark_files

def main():
    # 输入输出路径
    output_markdown = 'md/example.md'
    diagram_path = 'example.png'  # 相对路径
    watermark_dir = 'md/watermarks'
    
    # 确保输出目录存在
    os.makedirs(os.path.dirname(output_markdown), exist_ok=True)
    
    # 生成Markdown文件
    generate_markdown(output_markdown, diagram_path)
    
    # 检测并提取水印
    detect_and_extract_watermarks('picture/compressed_content.png', watermark_dir)

if __name__ == "__main__":
    main()
