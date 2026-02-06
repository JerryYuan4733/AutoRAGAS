# RAG知识库手册

# 操作流程

## 主界面

![image.png](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/ABmOoWbVVAWPVOaw/img/c7c76a5b-7f59-48b9-9a86-53b96531614f.png)

如果把 RAGFlow 比作一个\*\*“智能客服工厂”**，那么这个界面就是您的**“总控台”**。您将在这里完成两个最核心的工作：**“进货”**（上传知识文档）和**“验货”\*\*（测试问答效果）。

以下是主界面各板块的详细功能解读：

---

### 顶部导航栏：您的“指挥中心”

这是最顶端的黑色长条区域，包含您在系统中最常用的功能入口。

* **🏠 (首页)：** 随时点击这个小房子图标，就能回到您现在看到的这个总览界面。

* **知识库 (核心功能)：** 相当于\*\*“仓库”\*\*。这是您工作最频繁的地方，所有的文档（PDF、Excel、Word）都要在这里创建分类并上传。

* **聊天 (核心功能)：** 相当于\*\*“体验店”\*\*。当您传好文档后，要点击这里去和 AI 对话，测试它答得准不准。

* **文件管理：** 如果您想查看上传过的所有原始文件列表，可以在这里找。

_(注：右侧的“搜索”、“智能体”、“记忆”属于进阶功能，初期维护知识库时暂时用不到，可以先忽略。)_

---

### 中间核心区：两大板块

界面主体分为上下两排卡片，分别对应了 AI 知识库搭建的两个阶段。

#### 🟢 上半部分：知识库 (Knowledge Base) —— “原材料仓库”

这一排展示了目前系统中已经建立的知识分类。每一个方块（卡片）代表一个独立的知识主题。

* **例子：**

  * **“终端销售”**：可能存放了销售话术、产品卖点文档。

  * **“天一泓公司政策知识库”**：可能存放了员工手册、报销流程等 PDF 文件。

  * **“运营部-Q&A问答对”**：这应该就是运营同事整理好的 Excel 问答表，用于精准回答。

* **卡片信息含义：**

  * `1个文件` / `22个文件`：显示这个库里“喂”了多少份资料。

  * 时间戳：显示最后一次更新资料的时间。

* **你要做什么？**

  * 如果您有新的业务线，您需要点击右上角的 `Create` (新建) 按钮创建一个新卡片。

  * 如果您要更新旧资料，点击对应的卡片进去，上传新文件或删除旧文件。

#### 💬 下半部分：聊天 (Chat) —— “产品体验区”

这一排展示了不同的对话助手。您可以把每个卡片理解为一个配置好的\*\*“机器人客服”\*\*。

* **解读截图中的例子：**

  * **“设备技术咨询”**：这个机器人可能关联了技术手册的知识库，专门回答维修问题。

  * **“运营知识库”**：这个机器人可能关联了上面的运营 Q&A，供内部员工查询使用。

* **你要做什么？**

  * **日常测试：** 每次在“知识库”里更新了文档后，**一定要**来到这里，点开对应的聊天卡片，模拟用户提问（比如问：“报销流程是什么？”），看看 AI 的回答是否符合预期。

  * 如果回答不对，就说明上面的“知识库”里的文档没整理好，或者解析模式选错了。

---

#### 总结：日常工作流

看着这个界面，您的脑海里应该有这样一条清晰的操作动线：

1. **准备资料：** 在电脑上整理好 Word 或 Excel。

2. **入库（点击上方“知识库”）：** 找到对应的卡片（例如“公司政策”），点进去上传文件，等待系统解析。

3. **测试（点击下方“聊天”）：** 找到对应的聊天窗口，提问测试。

## 上传并解析

这是知识库界面：

![image.png](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/ABmOoWbVVAWPVOaw/img/5a625389-5283-40fb-9742-aae8f1aa3aaf.png)

### 文件上传：把资料交给 AI

![image.png](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/ABmOoWbVVAWPVOaw/img/406a12a9-676d-4ebf-babb-5aac9116871f.png)\->>>>>![image.png](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/ABmOoWbVVAWPVOaw/img/cb0d08f2-e8f8-40dc-a786-69ebb54938a1.png)

当您点击右上角的 ➕ 新增文件 按钮时，就开始了“喂”数据的过程。

操作步骤： 点击按钮 -> 选择本地文件（Word, Excel, PDF, PPT等） -> 确认上传。

注意： 此时文件只是“躺”在服务器里，AI 还读不懂，必须经过下一步的“解析”。

![image.png](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/ABmOoWbVVAWPVOaw/img/91e8924a-4462-4b2f-a85f-76f6f177879b.png)

始终勾选"应用全局自动元数据设置"：

![image.png](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/ABmOoWbVVAWPVOaw/img/6141e623-19f7-40f7-b979-71fb14f9fac9.png)

### 解析配置：告诉 AI 怎么读

由于不同文件（如 PPT、Excel、手册）的结构完全不同，您需要为每个文件指定正确的“阅读方式”。

（解析如何配置见下章：文档的类型和解析方法）

**操作步骤：**

*     在文件列表中，找到刚上传的文件。

*     点击该文件对应的 “解析” (Parser) 列（例如图中显示的 presentation 或 table 处）。

*     在弹出的设置中，选择我在培训中要求的解析模式（如：PPT 选 Presentation，手册选 Manual）。

**状态检查：**

*     解析中：图标会转动，请耐心等待。

*     ✅ 绿色圆点：代表解析成功，AI 已经成功提取了知识。

*     ❌ 红色圆点：代表解析失败，通常是因为文件加密、损坏或格式极其复杂。

解析进行中：

![image.png](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/ABmOoWbVVAWPVOaw/img/7e7e3667-fbaa-4a9f-84ae-57c7192d5611.png)

解析完成：

![image.png](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/ABmOoWbVVAWPVOaw/img/4a23df79-2b24-4f97-92c1-3d0c60bafa9d.png)

1. 质量验收：检查 AI 读得对不对

解析成功后，不要急着离开，运营人员需要进行简单的\*\*“验货”\*\*。

**查看解析结果： 点击文件名称。**

    ✅ 优质表现： 您能看到文字被整齐地切成了若干个“块”（Chunks），且文字内容没有乱码，逻辑清晰。

比如：

![image.png](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/ABmOoWbVVAWPVOaw/img/78fbda0c-3fbd-489a-a590-d7227847bd16.png)

    ❌ 劣质表现： 预览里全是乱码，或者一整页 PPT 的文字被挤成了一团。这时您可能需要联系技术人员调整参数，或重新整理原文档。

### 批量操作

你可以选择多个文件进行批量操作，但是注意确保每个文件的解析模式都被正确配置。

![image.png](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/ABmOoWbVVAWPVOaw/img/be7ef374-2641-41fc-8146-1157a20e1a44.png)

## 对话测试

找到自己部门的聊天：

![image.png](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/ABmOoWbVVAWPVOaw/img/c563ca59-c015-4212-9fac-8f768e88e07c.png)

![image.png](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/ABmOoWbVVAWPVOaw/img/2b1ee968-e2bf-4cd4-94d3-eed2f4bf9724.png)

不用关心聊天设置，这些配置技术人员会提取配置好。

1. 左侧栏：对话历史管理

这里存放着您所有的测试记录。

* 新建会话 (New session)： 每次测试一个新话题时，建议开启新会话，避免旧的聊天上下文干扰 AI 的判断。

* 搜索历史： 当您积累了大量测试案例时，可以通过搜索框快速找到之前的对话。

1. 中间区：模拟用户对话（核心验货区）

这是模拟真实用户提问的地方。

引用来源（小图标）： 注意看 AI 回答下方的绿色图标（如 faqs记录.xlsx）或 Fig. 2 等字样。

    运营关注点： 点击这些图标，系统会直接定位到知识库中的原始片段。如果 AI 答错了，通过这个图标您就能瞬间发现是哪份文档、哪个段落写得有问题。

输入框： 模拟用户的各种“刁钻”问法，看 AI 能否接得住。

**运营人员的“验货”三部曲**

* **首问：** 问一个文档里的标准问题，看 AI 能否直接提取到答案。

* **追问：** 换一种不专业的问法（比如用大白话或方言），看 AI 能否通过“语义理解”匹配到知识。

* **反查：** 点击回答下方的引用文档，确认 AI 没有“张冠李戴”。

# 文档类型和解析方法

**所有解析方式和对应的文档格式对照表见附录1**

## General解析方法

### 支持的文件格式和适用条件

**适用场景：** 大多数无法归类的文档，或者格式简单的纯文本说明。

此解析方法支持：MD, MDX, DOCX, XLSX, XLS (Excel 97-2003),

PPT, PDF, TXT, JPEG, JPG, PNG, TIF, GIF, CSV, JSON, EML, HTML

但仍然只建议使用md或者docx格式的文档

### 解析逻辑

系统会像切香肠一样，按照设定的长度（Token数），机械地把文章切成一段一段。它不一定能完美识别段落结构，主要保证内容都被录入。

### 配置

![image.png](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/ABmOoWbVVAWPVOaw/img/09ee14d9-722b-461c-a817-99bcb875be0f.png)

* **Chunk  (分块大小)：** 相当于“每一口吃多少字”。设得太大，AI 检索时会读太多无关信息；设得太小，句子可能被切断。_建议值：通常 512 或 1024。_

* **Delimiter (分隔符)：** 告诉系统遇到什么符号就切一刀（比如句号、换行符）。

### 元数据(可选)

![image.png](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/ABmOoWbVVAWPVOaw/img/d44cd78f-7693-4a1b-8d7c-e7c39b1a1d70.png)

注意：如果要添加元数据，建议要在解析文档前配置好元数据，因为元数据是在解析的过程中提取的。在文件的解析配置弹窗中，先勾选 “自动元数据” 开关。

#### 什么是元数据？（生活化类比）

想象你正在管理一个巨大的仓库，里面有几千个包裹。

* 普通搜索： 你喊一嗓子“谁家里有苹果？”，AI 要翻遍所有包裹内容。

* 元数据搜索： 每个包裹外面都贴了标签——水果类型：苹果、产地：山东、入库日期：2026-02-01。

* 作用： 定义这些标签的格式（比如必须标记“产地”），然后让 AI 这个“智能分拣员”在解析时自动填好。

#### 核心操作：如何配置一个“智能标签”？

![image.png](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/ABmOoWbVVAWPVOaw/img/560df5e1-f332-482e-97b7-dbfed8c180c4.png)

根据您提供的截图，运营人员在设置元数据字段时需要填写三个核心项： **A. 字段名称 (Field) —— 给标签起名**

* 怎么填： 建议使用英文或拼音（如 device\_type 或 chan\_pin），方便系统后台识别。

* 用途： 它是这个信息的唯一身份 ID。

**B. 描述 (Description) —— 告诉 AI “找什么”**

* 这是最关键的一步！ 你在用自然语言给 AI 下指令。

* 示例（参考截图）： “请识别这段文字中出现的设备型号是什么？”

* 运营技巧： 描述越具体，AI 找得越准。不要只写“型号”，要写“请从文中提取具体的设备硬件型号名称”。

**C. 值 (Value) 与 限制规则 —— 规范答案**

* 限制为已定义的值： 开启后，AI 只能从你给出的选项里选。

* 示例： 你定义了 型号1, 型号2, 型号3。如果文中出现了“老款型号4”，AI 会因为不在选项内而略过，从而保证数据的整齐。

1. **为什么要费力配置元数据？**

    对运营来说，配置好元数据有两大核心好处：

    精准过滤（降噪）：

        如果用户问：“AX-100 型号的保修期多长？”

        系统会先通过元数据过滤掉所有不属于 AX-100 的文档，只在精准的范围内找答案。这能极大减少 AI “胡言乱语”的概率。

    结构化统计：

        你可以轻松看到知识库里：关于“型号1”的文档有多少份，关于“北京地区”的政策有多少条。

2. **运营操作流程 (SOP)**

开启开关： 在文件的解析配置弹窗中，先勾选 “自动元数据” 开关。

进入设置：

可以直接点击"设置元数据"

![image.png](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/ABmOoWbVVAWPVOaw/img/f9f24682-06fd-464d-9691-1db8f8af3bc4.png)

![image.png](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/ABmOoWbVVAWPVOaw/img/c7d057a3-7175-4d00-9b5a-55e13c82aee8.png)

也可以：数据管道->自动元数据 设置

![image.png](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/ABmOoWbVVAWPVOaw/img/afcc5926-14ef-4f75-a828-c2577c08e8da.png)》》》》![image.png](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/ABmOoWbVVAWPVOaw/img/6345a8c1-0ed1-446f-ad9a-bf68169837c6.png)

添加字段：

 点击 + 号，按照上面的 A/B/C 三步定义你想要的标签（如：业务分类、紧急程度、适用人群）。

![image.png](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/ABmOoWbVVAWPVOaw/img/c0849583-4259-4387-ac16-1c87c21a5308.png)

![image.png](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/ABmOoWbVVAWPVOaw/img/c81ea5b7-0b6b-435e-8376-d44544b20cf9.png)

##### 是否启用 "限制为已定义的值"？

如果启用 "限制为已定义的值"，那么就代表提取的内容只能限定在自定义的“值”当前也就是枚举类型。

比如：如果我们设置一个日期，那么不应该启用 "限制为已定义的值"，因为日期范围太大了。如果我们设置产品型号，我们可以通过启用 "限制为已定义的值"，来限制产品型号的选项有哪些，防止AI提取到一个不存在的产品型号。

![image.png](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/ABmOoWbVVAWPVOaw/img/df78c0c8-0973-4b3a-bdc2-89fa4ecfdb95.png)

最后，保存解析： 保存后重新点击“解析”。AI 就会在切分文档的同时，像考卷打分一样，把每一段对应的标签填好。

### 文档规范

文档应当层次分明，有大标题，小标题等层次结构，尽量不要包含图片或者表格。如果包含图片和表格，需要在图片和表格的上下文对图片和表格做出解释，表格应当简洁。

| **✅ 优质文档 (AI 喜欢)** | **❌ 劣质文档 (AI 可能会晕)** |
| --- | --- |
| **层级分明：** 标题使用 Word 标准的“标题1、标题2”样式。 | **格式混乱：** 全文没有分段，或者用空格键来做缩进。 |
| **标点规范：** 句子结束有明确的句号。 | **缺乏标点：** 文字堆砌，甚至用截图代替文字。 |
| **内容连续：** 每一段话把一件事情讲清楚。 | **过度排版：** 为了美观把一句话拆成好几行，中间插入大量装饰性符号。 |

## Q&A解析方法

### 支持的文档格式和适用条件

**适用场景：** 客服话术库、FAQ（常见问题解答）、通过 Excel 整理好的知识点。

此块方法支持 **excel** 和 **csv/txt** 文件格式。

### 解析逻辑

系统会自动寻找“问题”和“答案”的对应关系。如果是 Excel，它通常默认第一列是问题，第二列是答案。

### 配置

没有需要手动配置的参数

![image.png](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/ABmOoWbVVAWPVOaw/img/8cc4d220-64e8-4783-819c-5197dc5be07a.png)

### 文档规范

1. 所有的Q&A问答对文档只能有两列，第一列是"问"，第二列是"答"

2. 如果文件是 **excel** 格式，则应由两个列组成:       **不要有标题**：一个提出问题，另一个用于答案。  一行一个问答对。不要合并单元格！

3. 如果文件是 csv/txt 格式       以 UTF-8 编码且用 TAB 作分开问题和答案的定界符。

未能遵循上述规则的文本行将被忽略，并且 每个问答对将被认为是一个独特的部分。

| **✅ 优质文档** | **❌ 劣质文档** |
| --- | --- |
| **问题穷举：** 一个标准答案对应多个不同问法的“相似问”（可以在 Excel 中多加几列相似问）。 | **合并单元格：** Excel 中为了好看，把多个问题合并到一个大单元格里。 |
| **答案独立：** 答案列包含完整的上下文，不要写“见上文”。 | **依赖上下文：** 答案里写“如同上述操作”，但在检索时 AI 看不到“上述”。 |

举例excel格式的文件(**推荐**)：

![image.png](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/ABmOoWbVVAWPVOaw/img/fb90b3a4-5c4e-44ce-a9d7-886435e01e45.png)

## 结构化数据解析 (Table)

### 支持的文件格式和适用条件

**适用场景：** 产品参数表、价格表、员工通讯录等纯数据表格。 **支持格式：** Excel, CSV。

### 解析逻辑

**解析说明：** 每一行会被作为一个完整的数据条目。

### 配置

没有额外需要配置的参数

![image.png](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/ABmOoWbVVAWPVOaw/img/a51f63cc-5962-4dd1-a814-cdc07c2ed2c7.png)

### 文档规范

* **✅ 优质文档：** 标准的二维表格，第一行是表头（如：型号、价格、颜色）。

* **❌ 劣质文档：** 复杂的嵌套表头、斜线表头、表头在侧面的表格。

示例：

![table-02.e4d2487c.svg](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/ABmOoWbVVAWPVOaw/img/16210616-7f62-4702-ba39-18ebc88abccb.svg)

## 专业文档解析

这四类专门针对特定排版的 PDF/Word 进行了优化：

| **模式** | **适用场景** | **解析特点** | **文档要求 (重点)** |
| --- | --- | --- | --- |
| **Manual (手册)** | 包含大量层级标题的操作手册、说明书。 | 极度依赖标题层级来识别内容块。 | **必须有清晰的目录结构**。如果 PDF 左侧没有导航目录，解析效果会大打折扣。 |
| **Paper (论文)** | 学术论文。 | 能够识别双栏排版、摘要、参考文献。 | 必须是标准的学术论文排版（如双栏）。 |
| **Book (图书)** | 小说、长篇教材。 | 按章节切分，保留长文本的连贯性。 | 章节标题必须显著，正文段落清晰。 |
| **Laws (法律)** | 法律法规、公司制度。 | 严格保留条款编号（如“第一条”、“1.1”）。 | 严禁打乱条款序号，**条款编号必须标准**（如“第一章”而不是“一、”混用）。 |

### 配置(上面4类的配置相同)

元数据操作参考上文General的

![image.png](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/ABmOoWbVVAWPVOaw/img/7dadd984-5ca4-412b-8839-950c95af0502.png)

| **模式** | **AI 在后台偷偷干了什么** | **关注点** |
| --- | --- | --- |
| **Presentation** | 尝试把 PPT 里的图表和文本对应起来。 | 自动问题提取非常重要，因为 PPT 往往字少，需要 AI “脑补”。自动问题设置为5，关键词提取设置为2。 |
| **Picture** | 开启文字识别 (OCR)，把图里的字抠出来。 | 关键词提取很重要，能帮 AI 理解图片的核心主题。自动问题设置为2，自动关键词提取设置为15. |
| **One** | 把整份文件当成一个大块，不切碎。 | 适合短文，不需要生成太多关键词，否则会乱。自动问题设置为3，自动关键词提取设置为10. |
| **Tag** | 把它当成一份词典，不作为问答来源。 | 通常不需要自动问题提取，设置为0，自动关键词提取设置为1。 |

元数据设置：

![image.png](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/ABmOoWbVVAWPVOaw/img/9eacd6c4-a53c-411b-b8ef-90ba2fa9ff29.png)

示例：

manual：

分界清晰

![manual-02.1a214f22.svg](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/ABmOoWbVVAWPVOaw/img/567ce4a7-7d26-4f13-b2e3-e9dd6a6bd6dd.svg)

law：

![law-01.7070b7b3.svg](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/ABmOoWbVVAWPVOaw/img/0ff74664-f566-4c6f-9697-a90f62457d7d.svg)

book：

![book-04.594d0d1a.svg](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/ABmOoWbVVAWPVOaw/img/ab12f271-f85d-40ba-b359-f6f08336869e.svg)

paper：

![paper-01.e0019dcd.svg](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/ABmOoWbVVAWPVOaw/img/91eb6a51-e8c1-4633-9da6-9316e564ba77.svg)

## 特殊解析 (Presentation / Picture / One / Tag)

### 演示文稿 (Presentation)

适用： PPT 文件。

说明： AI 会提取每页 PPT 的文字。

❌ 避坑： 如果 PPT 里全是截图（没有可选中的文字），AI 是读不到内容的（除非开启 OCR，但速度慢）。

### 整体模式 (One)

适用： 非常短的文件，且内容绝对不能拆分。

逻辑： 整个文件作为一个整体（一个 Chunk）。

✅ 场景： 一个只有 200 字的公司简介。

❌ 避坑： 千万别传几万字的书进去，否则超出了 AI 的单次处理上限，会直接报错或被截断。

### 标签模式 (Tag)

适用： 这不是用来回答问题的，而是给其他文件“打标签”的词库。

场景： 比如你有一堆车型的标签，用于后续检索过滤。

### 示例

tag：

![tag-01.ff996302.svg](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/ABmOoWbVVAWPVOaw/img/a618c5f7-addd-4fa1-a8de-c376624b8ff0.svg)

one：

完整的一个文档作为一个整体。

![one-02.0adb16f8.svg](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/ABmOoWbVVAWPVOaw/img/38ab8102-1c3f-4a18-a11c-c785e6c6dcf0.svg)

presentation：

![presentation-01.06115027.svg](https://alidocs.oss-cn-zhangjiakou.aliyuncs.com/res/ABmOoWbVVAWPVOaw/img/8a0f346f-1675-49b3-823c-b83fd99d9fe8.svg)

# 文档规范

## 黄金法则

* **垃圾进，垃圾出 (Garbage In, Garbage Out)：** 哪怕 RAGFlow 再强大，如果文档里充满了错别字、乱码、或者逻辑不通的句子，AI 绝对回答不好。

* **Excel 是永远的神：** 如果你有精力整理，**Q&A 模式 + Excel** 是目前让 AI 回答最准确的方式。把用户常问的问题整理在 A 列，标准话术放在 B 列。

* **PDF 避坑：** 尽量不要上传“图片转 PDF”的文件（即文字无法选中的 PDF）。如果必须传，请确保文字清晰端正。

* **段落独立性：** 想象你在写一个个独立的知识卡片。每一段话（或每一个分块）最好能独立读懂，不要过度依赖“见上一页”。

## 格式与排版规范

AI 喜欢结构清晰的纯文本，不喜欢复杂的视觉设计。

### 推荐的文件格式

提供Q&A问答对最好，但如果没办法提供Q&A问答对，那么：

* **首选：** `.md` (Markdown), `.txt`, `.docx` (Word 文档)。

* **次选：** `.pdf` (必须是文字版，**严禁使用**扫描版/图片版 PDF)。

* **避免：** `.pptx` (PPT 内容如果不转成大段文字，AI 很难理解上下文)，`.xlsx` (除非是简单的二维表，否则不要用 Excel 存文本)。

### 标题层级要严格

AI 依靠标题来理解段落的主题。

* **使用标准层级：** 必须使用 Word 或 Markdown 的标准标题功能（H1, H2, H3）。

* **不要用字号代替标题：** 不要只是把字加粗放大当标题，要在软件里选择“标题1”、“标题2”。

### 表格与图片的特殊处理

* **图片：** AI **看不到**文档里的图片内容。如果是流程图或截图，**必须**在图片下方用文字详细描述图片里的信息。

* **表格：**

  * **能不用就不用：** 尽量转化为文字列表。

  * **如果必须用：** 严禁使用“合并单元格”或复杂的嵌套表。必须是简单的“行-列”对应关系。

## 内容写作规范

这是最重要的一点。AI 会把文章切成小块，我们需要保证**每一块切下来都能独立读懂**。

### 原则一：上下文独立 (Contextual Independence)

避免使用“它”、“上述”、“如下图所示”等指代词，因为 AI 切片时可能切不到上一段，导致它不知道“它”是谁。

* **❌ 错误写法：**

    > 产品具有防水功能。**它**符合 IP68 标准，**该标准**意味着可以在水下工作。 _(如果 AI 只切到了后半句，它不知道“它”是指产品，也不知道 IP68 是指防水。)_

* **✅ 正确写法：**

> Model-X 智能手表具有防水功能。Model-X 符合 IP68 防水标准，IP68 标准意味着 Model-X 可以在 1.5米深的水下工作 30 分钟。 _(哪怕只把这一句拿出来，谁都能读懂。)_

### 原则二：段落短小精悍

不要写长篇大论不换行。

* **建议：** 每个段落最好只讲**一个**具体的知识点。

* **长度：** 单个段落建议控制在 200-500 字之间。如果太长，请拆分成小标题或列表。

### 原则三：关键词显性化

用户提问时会用很多不同的词，文档里要尽量覆盖这些词。

* **建议：** 在文档开头或结尾，增加一个 `【相关关键词】` 模块，罗列该文档涉及的专有名词、别名、俗称。

  * _例如：_ 官方名称是“人力资源管理系统”，关键词里可以加上“HR系统”、“EHR”、“考勤系统”。

## 最佳实践结构：QA 问答对

对于常见问题（FAQ）或操作手册，**最适合 RAG 的格式是“问答对”**。这种格式检索匹配度最高。

### ✅ 推荐格式 (Q&A)

如果您正在整理 FAQ，请直接遵循以下格式：

> **Q: \[用户可能会问的问题\]A:** \[直接、准确的答案，包含所有必要条件\]

**示例：**

> **Q: 如何申请公司的加班餐补？A:** 申请公司加班餐补需要满足两个条件：1. 加班时间超过晚上 20:00；2. 在钉钉系统中提交“加班申请”。满足条件后，请在钉钉“报销流程”中上传餐饮发票，报销额度上限为 50 元/次。

### ❌ 避免的格式 (多轮对话式)

不要把文档写成剧本或聊天记录，AI 很难从中提取确切的规则。

## 自检

在将文档上传到知识库之前，请对照检查：

```plaintext
[ ] 文件格式： 是 Word 或 Markdown 吗？（不是扫描件）

[ ] 标题清晰： 使用了 H1/H2 等标准标题样式吗？

[ ] 拒绝指代： 是否把“它/这个/上述”替换成了具体的名词？

[ ] 信息补全： 图片里的信息是否都用文字写出来了？

[ ] 单点单义： 每一个段落是否只讲清楚了一件事？

```

# 附录

## 解析方式-文档格式支持  对照表

| **模板名称** | **描述** | **支持的文件格式** |
| --- | --- | --- |
| **通用 (General)** | 文件根据预设的分块 Token 数量进行连续分块。 | MD, MDX, DOCX, XLSX, XLS, PPT, PDF, TXT, JPEG, JPG, PNG, TIF, GIF, CSV, JSON, EML, HTML |
| **问答 (Q&A)** | 提取相关信息并生成问答对，用于回答问题。 | XLSX, XLS, CSV/TXT |
| ~~**简历 (Resume)**~~ | ~~仅限企业版。您也可以在 demo.ragflow.io 上试用。~~ | ~~DOCX, PDF, TXT~~ |
| **手册 (Manual)** | 适用于技术手册解析。 | PDF |
| **表格 (Table)** | 使用 TSI 技术进行高效的表格数据解析。 | XLSX, XLS, CSV/TXT |
| **论文 (Paper)** | 针对学术论文排版进行优化。 | PDF |
| **图书 (Book)** | 适用于长文本书籍解析。 | DOCX, PDF, TXT |
| **法律 (Laws)** | 针对法律条文、法规文件进行优化。 | DOCX, PDF, TXT |
| **演示文稿 (Presentation)** | 针对幻灯片内容进行解析。 | PDF, PPTX |
| **图片 (Picture)** | 纯图片解析。 | JPEG, JPG, PNG, TIF, GIF |
| **整体 (One)** | 每个文档被视为一个完整的块进行分块（不切分）。 | DOCX, XLSX, XLS, PDF, TXT |
| **标签 (Tag)** | 该数据集作为其他数据集的标签集使用。 | XLSX, CSV/TXT |
