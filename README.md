# PNG LSB 文本嵌入工具

这个仓库里的 `pnglsbInserter.py` 可以把任意文本嵌入 PNG 图片中，方便被 `zsteg` 检测。

嵌入策略如下：

- 每个像素写入 1 bit
- 使用红色通道最低位（Red LSB）
- 按行优先顺序写入（x -> y）

负载格式：

- 4 字节魔数：`ZSTG`
- 4 字节长度：小端 `uint32`
- N 字节正文：按指定编码（默认 `utf-8`）

## 文件说明

- `png_lsb_Inserter.py`：把文本写入 PNG
- `png_lsb_extracter.py`：按同样规则提取文本

## 环境要求

- Python 3.9+
- Pillow

安装依赖：

```bash
pip install pillow
```

## 基本用法

### 1) 直接生成新载体图并嵌入文本
```bash
python png_lsb_Inserter.py "hello from lsb" -o out.png
```

### 2) 在已有 PNG 上嵌入文本

```bash
python pnglsbInserter.py "flag{demo}" -i miku.png -o miku_with_hint.png
```

### 3) 指定编码

```bash
python pnglsbInserter.py "你好，世界" -o out_utf8.png --encoding utf-8
```

## 验证嵌入结果

脚本写入成功后会提示：

```text
try: zsteg <output.png>
or : zsteg <output.png> -E b1,r,lsb,xy
```

你也可以用仓库内提取脚本验证：

```bash
python png_lsb_extracter.py out.png
```

## 容量说明

可用容量（bit）：

```text
width * height
```

所需容量（bit）：

```text
(len(text.encode(encoding)) + 8) * 8
```

其中额外的 `8` 字节来自魔数和长度头。

如果载体图像像素不够，程序会报错：

```text
carrier too small: need ... have ...
```

## 常见问题

1. `input png not found`
   - 检查 `-i` 路径是否正确。

2. `embed failed: carrier too small`
   - 换更大的输入图，或减少嵌入文本长度。

3. 提取时报 `magic not found in red-channel LSB`
   - 目标图不是由该脚本格式写入，或写入通道/顺序不匹配。
