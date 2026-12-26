#!/ -*- coding: utf-8 -*-
"""Authored per-object judgements (the analyst's part of the audit).

Fields
------
label_card   : the collector's own group/place line on the katalogkort (verbatim
               Swedish, OCR-checked by eye where it matters). "" = card has none.
place_card   : the card's place line, if any.
form         : 形制判断 -- parts and workmanship seen in the image or read off the
               record's material/technique fields. No ethnic inference here.
c1 / c2 / c3 : the three admitted criteria, written out per object.
verdict      : 可判白族 / 可判非白族 / 两属皆像 / 无法判
basis        : which criterion carried the verdict (①②③, or 无)
grade        : A / B / C  (see README for the definition)
note         : caveats, record conflicts
"""

ROWS = {
    # ---- A. 卡注 "Hsi-o Lo-lo" -------------------------------------------
    "1935.50.3714": dict(
        label_card="Hsi-o Lo-lo", place_card="",
        form="黑布童鞋一对，鞋面无虎头、无银饰，仅鞋尖一道丝线绣缘；平底纳帮，鞋口直。",
        c1="1 有：卡注族名 Hsi-o Lo-lo（Lo-lo 系旧称，指彝语支人群）",
        c2="元江—滇中一线，距大理白族核心区约 200 km 以上，仅作参考",
        c3="不像：白族童鞋以虎头鞋/猫头鞋为主（虎面、立耳、绣须），此件素面尖头，无虎面部件",
        verdict="可判非白族", basis="①", grade="A",
        note="现代记录族属字段为空，卡上原有标注"),
    "1935.50.3715": dict(
        label_card="Hsi-o Lo-lo", place_card="",
        form="童鞋一对，鞋尖及鞋面密布丝线绣，鞋底为布纳底；无金属件。",
        c1="1 有：卡注 Hsi-o Lo-lo",
        c2="现代记录另注采集地为印度支那，与卡注族名冲突，仅作参考",
        c3="不像：绣面为满绣几何小花，非白族童鞋的虎头/鱼尾整幅绣面",
        verdict="可判非白族", basis="①", grade="A",
        note="卡（Hsi-o Lo-lo）与现代记录（Indokina）不一致，两者均非白族"),
    "1935.50.3717": dict(
        label_card="Hsi-o Lo-lo", place_card="",
        form="白棉布腰带，两端以黑线织出几何/回纹饰带；无绣、无银。",
        c1="1 有：卡注 Hsi-o Lo-lo",
        c2="无地点，仅作参考",
        c3="不像：白族腰带以绣花或扎染为主（鹤庆、周城一带），此件为白地黑纹织花，两端饰带式样在白族谱系中无对应件",
        verdict="可判非白族", basis="①", grade="A",
        note=""),
    "1935.50.3718": dict(
        label_card="Hsi-o Lo-lo", place_card="",
        form="黑布双层围腰，上窄下宽，胸片作围兜式；边缘白线盘绣卷草连续纹，中央团花；领口一对大号金属挂钩（原记录作 hyska i vikmetall）。",
        c1="1 有：卡注 Hsi-o Lo-lo，并自注“此类亦为汉人所戴”",
        c2="无地点，仅作参考",
        c3="像：上窄下宽兜式、黑地白线盘绣缘、领口金属挂钩——与白族妇女围腰的系挂方式与缘饰工艺同法；不像：白族围腰多见扇形蓝/藏青地配碎花飘带（鹤庆甸南），此件纯黑双层、无飘带",
        verdict="两属皆像", basis="①③", grade="A",
        note="卡上自注“汉人也戴”，说明该型在滇中为跨族共用；形制不能单独定族"),
    "1935.50.3719": dict(
        label_card="Hsi-o Lo-lo", place_card="",
        form="黑地围腰，蓝布里，缘饰为素线绣并缀细缎带；无金属件。",
        c1="1 有：卡注 Hsi-o Lo-lo",
        c2="无地点，仅作参考",
        c3="像：黑地围腰+缘饰缎带的层叠做法与白族围腰接近；不像：无兜式胸片、无镶滚多层边",
        verdict="两属皆像", basis="①③", grade="B",
        note="无 ≥400px 影像，形制仅据记录文字"),
    "1935.50.3720": dict(
        label_card="Hsi-o Lo-lo", place_card="",
        form="棉线流苏一对，束扎成穗，用于发饰；无绣、无银。",
        c1="1 有：卡注 Hsi-o Lo-lo",
        c2="无地点",
        c3="无法比：流苏为跨族通用件，白族头饰虽有绒球但形制不同",
        verdict="可判非白族", basis="①", grade="A",
        note=""),
    "1935.50.3721": dict(
        label_card="Hsi-o Lo-lo", place_card="",
        form="少女帽：黑布环状帽圈，顶部敞开，前缘起尖作尾；蓝/粉绳滚边，绸地彩绣花卉；两侧垂链挂银铃二枚及爪形护符（鸟爪）。",
        c1="1 有：卡注 Hsi-o Lo-lo",
        c2="无地点",
        c3="像：有彩绣、银铃、滚边，这些部件白族少女帽也用；不像：开顶环状+尖尾的骨架，白族为包头式或鱼尾/虎头帽；垂爪护符在彝、苗、白诸族共见，不能指认白族",
        verdict="可判非白族", basis="①", grade="A",
        note="形制不像白族少女帽；银铃与绣花为共有部件，不构成白族证据"),
    "1935.50.3722": dict(
        label_card="Hsi-o Lo-lo", place_card="",
        form="缎地帽：深紫黑缎为地，白、宝蓝缎条贴布成带状装饰；开顶、前缘尖尾同上件；无绣、无银。",
        c1="1 有：卡注 Hsi-o Lo-lo",
        c2="无地点",
        c3="不像：白族帽饰以绣、银泡、绒球为主，未见以缎条贴布开顶成帽者",
        verdict="可判非白族", basis="①", grade="A",
        note="与 3721 同型异工"),
    "1935.50.3723": dict(
        label_card="Hsi-o Lo-lo", place_card="",
        form="独立立领片：蓝棉布为地，硬衬起领，上缘一道黄绿地绣带；领口一排金属领扣（原记录作 silverprydnader）。",
        c1="1 有：卡注 Hsi-o Lo-lo",
        c2="无地点",
        c3="像：立领+金属领扣+缘饰绣带，正是白族女装立领的做法（周城型立领右衽、鹤庆藏青坎肩均以领扣系合）；不像：白族立领多与大襟连裁，此为可卸独立领片；银饰为钩扣而非白族常见的银链挂扣",
        verdict="两属皆像", basis="①③", grade="A",
        note="独立领片在滇中彝、汉、白均有使用，形制不足以定族"),
    "1935.50.3724": dict(
        label_card="Hsi-o Lo-lo", place_card="",
        form="格纹（plaid）棉布女裤，机缝；裤腰另缝布带。",
        c1="1 有：卡注 Hsi-o Lo-lo",
        c2="无地点",
        c3="不像：白族女裤以素色蓝/黑土布为主，格纹机缝布为外来机织布，白族谱系内无对应件",
        verdict="可判非白族", basis="①", grade="A",
        note="机缝+格纹布说明 1933 年滇中已有机制布流入"),
    "1935.50.3725": dict(
        label_card="Hsi-o Lo-lo", place_card="",
        form="女短上衣，绸绣加银饰（记录文字）；无 ≥400px 影像。",
        c1="1 有：卡注 Hsi-o Lo-lo",
        c2="无地点",
        c3="无法比：无影像，仅知有绸绣与银饰",
        verdict="可判非白族", basis="①", grade="B",
        note="形制未能目验"),
    "1935.50.3726": dict(
        label_card="", place_card="",
        form="白棉布窄黑条纹内衣，袖片用绸；卡注“nr 3725 之内衣”。无影像。",
        c1="无：卡上无族名村名，仅注从属关系",
        c2="无地点",
        c3="无法比：无影像",
        verdict="无法判", basis="无", grade="C",
        note="随 3725 成套，但不能据所属套转嫁族属"),
    # ---- B. 卡注 "Da-ming-an (Damian)" ------------------------------------
    "1935.50.3729": dict(
        label_card="", place_card="Da-ming-an (Damian)",
        form="黑布女鞋一对，鞋面丝线绣花；平底。",
        c1="1 有：村名 Da-ming-an（Damian）",
        c2="Da-ming-an 对应元江县城南 3 km 大明庵村（澧江街道那整社区），与白族聚居区无涉，仅作参考",
        c3="不像：无白族绣鞋的翘头/鱼尾式样",
        verdict="可判非白族", basis="①", grade="A",
        note="村名对应见 lesing-itinerary.csv 第 3 行，B 级"),
    "1935.50.3730": dict(
        label_card="", place_card="Da-ming-an (Damian)",
        form="暗红地腰/围腰带，绸绣花卉、盘线勾边，缀成组银泡；一端黑布包边白线缉。",
        c1="1 有：村名 Da-ming-an",
        c2="同上，仅参考",
        c3="像：绣花+银泡的腰饰做法与白族围腰带接近；不像：白族腰带以挑花或扎染为主，成组银泡排饰更近彝语支",
        verdict="可判非白族", basis="①", grade="A",
        note="形制两可，村名定案"),
    "1935.50.3731": dict(
        label_card="", place_card="Da-ming-an (Damian)",
        form="银圈耳坠一对：细圈锤揲，中段缠丝，末端花丝球；圈上刻有汉字/记号。",
        c1="1 有：村名 Da-ming-an",
        c2="同上",
        c3="像：银圈+花丝球为滇西银匠通用做法（鹤庆银器亦然）；不像：白族耳坠多为灯笼形/银泡坠，非大圈",
        verdict="可判非白族", basis="①", grade="A",
        note="器形跨族通用，村名为唯一定案依据"),
    "1935.50.3732": dict(
        label_card="", place_card="Da-ming-an (Damian)",
        form="外套，记录称以印度支那银币作纽扣；无 ≥400px 影像。",
        c1="1 有：村名 Da-ming-an",
        c2="同上",
        c3="像：以银币作扣在滇西白、彝均有；无影像不能细比",
        verdict="可判非白族", basis="①", grade="B",
        note="银币作扣是 1930 年代滇西通货痕迹，非族属标志"),
    "1935.50.3733": dict(
        label_card="", place_card="Da-ming-an (Damian)",
        form="蓝棉布无袖对襟坎肩，圆领、五对盘扣（记录称圆银扣），素面无镶滚。",
        c1="1 有：村名 Da-ming-an",
        c2="同上",
        c3="像：圆领无袖坎肩即白族“领褂”形制（鹤庆甸北黑圆领无袖领褂）；不像：白族领褂尚黑、配银链挂扣、多镶滚，此件蓝布素面、无饰",
        verdict="可判非白族", basis="①", grade="A",
        note="形制为上窄下宽无袖坎肩，白族领褂为其一支，但村名指向元江"),
    "1935.50.3734": dict(
        label_card="", place_card="Da-ming-an (Damian)",
        form="额带：红、蓝布拼条，正面密排圆头金属泡钉（记录作银泡），两端系带。",
        c1="1 有：村名 Da-ming-an",
        c2="同上",
        c3="像：窄带箍额+正面密排银泡钉，与大理海东白族“窄帽帮箍额、排银尖齿与银泡钉”高度同法；不像：海东为尖齿+泡钉相间、附于帽帮，此件无尖齿、为独立额带",
        verdict="两属皆像", basis="①③", grade="A",
        note="部件级最接近白族的一件，但村名指向元江，并列保留"),
    "1935.50.3735": dict(
        label_card="", place_card="Da-ming-an (Damian)",
        form="深蓝棉布女裤，宽腰、直筒。",
        c1="1 有：村名 Da-ming-an",
        c2="现代记录误标 Tonkin（越南北部），与卡注冲突；族属字段填“man”（男性），非族名，仅作参考",
        c3="不像：宽腰直筒布裤为通用形制，白族谱系无特异件",
        verdict="可判非白族", basis="①", grade="A",
        note="记录冲突：卡注云南大明庵，现代记录地/族属双错"),
    "1935.50.3736": dict(
        label_card="", place_card="Da-ming-an (Damian)",
        form="女裙（kvinnorock），土布，蓝色饰边；无 ≥400px 影像。",
        c1="1 有：村名 Da-ming-an",
        c2="同上",
        c3="无法比：无影像；记录只言土布与蓝边",
        verdict="可判非白族", basis="①", grade="B",
        note=""),
    # ---- C. 卡注 "Tai la, Yüan-djiang" -----------------------------------
    "1935.50.3739": dict(
        label_card="Tai la", place_card="Yüan-djiang",
        form="布包，包面缀银泡与菱形银片，缘以彩线锁边。",
        c1="1 有：族名 Tai la + 地名 Yüan-djiang（元江）",
        c2="元江为傣、彝、哈尼聚居区，与白族聚居区相隔 200 km 以上，仅参考",
        c3="不像：银泡+菱形银片排饰为傣/彝佩饰法，白族包袋以绣花、扎染为主",
        verdict="可判非白族", basis="①", grade="A", note=""),
    "1935.50.3740": dict(
        label_card="Tai la", place_card="Yüan-djiang",
        form="蓝布女裙；无 ≥400px 影像。",
        c1="1 有：Tai la / 元江",
        c2="同上",
        c3="无法比：无影像",
        verdict="可判非白族", basis="①", grade="B", note=""),
    "1935.50.3742": dict(
        label_card="Tai la", place_card="Yüan-djiang",
        form="头帕，记录旁注“Taschenbuch”（卡上另写，疑为误记/随手注）；织物为细密条纹。",
        c1="1 有：Tai la / 元江",
        c2="同上",
        c3="不像：白族头帕为扎染或挑花整幅，此件为条纹织花",
        verdict="可判非白族", basis="①", grade="A", note="卡上“Taschenbuch”与头帕形制不符，疑为随手注"),
    "1935.50.3743": dict(
        label_card="Tai la", place_card="Yüan-djiang",
        form="头帕；无 ≥400px 影像。",
        c1="1 有：Tai la / 元江", c2="同上", c3="无法比",
        verdict="可判非白族", basis="①", grade="B", note=""),
    "1935.50.3744": dict(
        label_card="Tai la", place_card="Yüan-djiang",
        form="头帕端部：黑地，通体菱形格，内置卍字与小花，彩色（绿/橙/粉/蓝）纬起花，边缀绞股流苏，一侧蓝边。",
        c1="1 有：Tai la / 元江",
        c2="同上",
        c3="不像：纬起花（通经断纬式）织锦为傣/壮系统工艺，白族挑花为十字针在布面加绣，两者工艺不同",
        verdict="可判非白族", basis="①", grade="A", note=""),
    "1935.50.3745": dict(
        label_card="Tai la", place_card="Yüan-djiang",
        form="灰白头帕，蓝色菱格提花，幅面宽大。",
        c1="1 有：Tai la / 元江", c2="同上",
        c3="不像：同上，提花织造而非白族挑花/扎染",
        verdict="可判非白族", basis="①", grade="A", note=""),
    "1935.50.3746": dict(
        label_card="Tai la", place_card="Yüan-djiang",
        form="织花腰带；无影像。",
        c1="1 有：Tai la / 元江", c2="同上", c3="无法比",
        verdict="可判非白族", basis="①", grade="B", note=""),
    "1935.50.3748": dict(
        label_card="Tai la", place_card="Yüan-djiang",
        form="头帕，整幅织花，两端为细密条纹。",
        c1="1 有：Tai la / 元江", c2="同上",
        c3="不像：织花整幅，白族头帕为布地加绣/扎染",
        verdict="可判非白族", basis="①", grade="A", note=""),
    "1935.50.3749": dict(
        label_card="Tai la", place_card="Yüan-djiang",
        form="发带，高领式箍带；无 ≥400px 影像。",
        c1="1 有：Tai la / 元江", c2="同上", c3="无法比",
        verdict="可判非白族", basis="①", grade="B", note=""),
    "1935.50.3750": dict(
        label_card="Tai la", place_card="Yüan-djiang",
        form="蓝棉布男上衣（记录称 Mausjacka），侧襟系合（汉式）；无 ≥400px 影像。",
        c1="1 有：Tai la / 元江", c2="同上",
        c3="无法比：无影像；侧襟系合为汉式结构，白族男装为对襟/大襟",
        verdict="可判非白族", basis="①", grade="B", note=""),
    "1935.50.3763": dict(
        label_card="Tai la", place_card="Yüan-djiang",
        form="蓝棉布女裤，裤脚镶边。",
        c1="1 有：Tai la / 元江", c2="同上",
        c3="不像：宽腿裤+裤脚镶边为傣/彝常见，白族女裤无此镶法",
        verdict="可判非白族", basis="①", grade="A", note=""),
    "1935.50.3764": dict(
        label_card="Tai la", place_card="Yüan-djiang",
        form="蓝棉布女上衣；无 ≥400px 影像。",
        c1="1 有：Tai la / 元江", c2="同上", c3="无法比",
        verdict="可判非白族", basis="①", grade="B", note=""),
    "1935.50.3771": dict(
        label_card="Tai la", place_card="Yüan-djiang",
        form="蓝布女裙（记录 kjol bice kvennodräkt）；无 ≥400px 影像。",
        c1="1 有：Tai la / 元江", c2="同上", c3="无法比",
        verdict="可判非白族", basis="①", grade="B", note=""),
    # ---- D. 卡注 "Tai Kaw" ------------------------------------------------
    "1935.50.3751": dict(
        label_card="Tai Kaw", place_card="",
        form="白色绸里坎肩/背心，领缘饰细银链，另缝白绸里；对襟。",
        c1="1 有：族名 Tai Kaw",
        c2="无地点，仅参考",
        c3="像：领缘以银链作饰、坎肩形制，近白族领褂挂银链之俗；不像：白族领褂尚黑绒布地并配银三事，此件白绸里、蓝地",
        verdict="可判非白族", basis="①", grade="A", note="形制部分近白，族名定案"),
    "1935.50.3752": dict(
        label_card="Tai Kaw", place_card="",
        form="黑布短上衣，直筒宽袖，袖口红/白镶边；前襟粉红细边；下摆两道横向绣带并红边。",
        c1="1 有：Tai Kaw", c2="无地点",
        c3="不像：白族女上衣为右衽大襟、袖口绣花滚边、身长过胯；此件短身直筒、下摆横向绣带，近彝语支短衣",
        verdict="可判非白族", basis="①", grade="A", note=""),
    "1935.50.3753": dict(
        label_card="Tai Kaw", place_card="",
        form="深蓝围腰，上窄下宽；一侧为线迹刺绣，另一侧贴缝彩带（红、黑、绿、粉）；下缘横向绣带；赭色腰头。",
        c1="1 有：Tai Kaw",
        c2="无地点",
        c3="像：上窄下宽深蓝围腰+下缘绣带，与白族围腰（鹤庆甸南扇形围腰）外形同法；不像：双面异工（一面线绣一面贴布）、色带为缎条贴缝，白族围腰以单面挑花/平绣为主",
        verdict="两属皆像", basis="①③", grade="A",
        note="部件级最接近白族围腰的一件，但卡注 Tai Kaw，并列保留"),
    "1935.50.3754": dict(
        label_card="Tai Kaw", place_card="",
        form="耳套/护耳一对（örlapp）；无 ≥400px 影像。",
        c1="1 有：Tai Kaw", c2="无地点", c3="无法比",
        verdict="可判非白族", basis="①", grade="B", note=""),
    "1935.50.3755": dict(
        label_card="Tai Kaw", place_card="",
        form="发网（hårnät），线编；无 ≥400px 影像，记录亦无描述。",
        c1="1 有：Tai Kaw", c2="无地点", c3="无法比",
        verdict="可判非白族", basis="①", grade="B", note=""),
    "1935.50.3756": dict(
        label_card="Tai Kaw", place_card="",
        form="裙幅：黑地，下摆多层横带——细红白蓝边、宽红缎带、菱格小花绣带（多色丝线）、绿缎带、再叠细边。",
        c1="1 有：Tai Kaw", c2="无地点",
        c3="不像：白族女装以裤+围腰为主，裙装非其常服；多层缎带+菱格绣带的摆饰近彝/傣裙制",
        verdict="可判非白族", basis="①", grade="A", note=""),
    "1935.50.3757": dict(
        label_card="Tai Kaw", place_card="",
        form="头帕，防染（扎染式）成纹。",
        c1="1 有：Tai Kaw", c2="无地点",
        c3="像：防染成纹与白族扎染同法（周城扎染）；不像：白族扎染多蓝白大花，此件纹样细密、幅式不同",
        verdict="可判非白族", basis="①", grade="A",
        note="工艺同法不等于族属；防染在滇西多族通行"),
    "1935.50.3758": dict(
        label_card="Tai Kaw", place_card="",
        form="黑布短上衣，直筒宽袖，袖口红/白镶边；前襟蓝粉白条镶边；下摆红白横带。",
        c1="1 有：Tai Kaw", c2="无地点",
        c3="不像：同 3752，短身直筒、镶条式下摆，非白族右衽大襟长衣",
        verdict="可判非白族", basis="①", grade="A", note="与 3752 同型"),
    "1935.50.3759": dict(
        label_card="Tai Kaw", place_card="",
        form="深蓝围腰，下缘横贯线迹绣带；无 ≥400px 影像。",
        c1="1 有：Tai Kaw", c2="无地点",
        c3="无法比：无影像，仅知线绣下缘",
        verdict="可判非白族", basis="①", grade="B", note=""),
    "1935.50.3760": dict(
        label_card="Tai Kaw", place_card="",
        form="无袖上衣/背心（记录作 siustycke, utan ärmar），深蓝土布，贴缝缎带；无 ≥400px 影像。",
        c1="1 有：Tai Kaw", c2="无地点", c3="无法比：无影像",
        verdict="可判非白族", basis="①", grade="B", note=""),
    "1935.50.3761": dict(
        label_card="Tai Kaw", place_card="",
        form="大银圈耳坠一对，末端作锥形螺旋（konisk spiral），圈径大。",
        c1="1 有：族名 Tai Kaw（现代记录写作 tai-kaw）",
        c2="元江一带，仅参考",
        c3="不像：白族耳坠为小型灯笼/银泡坠，无大圈+锥形螺旋者",
        verdict="可判非白族", basis="①", grade="A", note=""),
    "1935.50.3762": dict(
        label_card="Tai Kaw", place_card="",
        form="绑腿一对，边饰丝绣；无 ≥400px 影像。",
        c1="1 有：Tai Kaw", c2="无地点",
        c3="无法比：白族无绑腿传统，但无影像不能细比",
        verdict="可判非白族", basis="①", grade="B", note=""),
    # ---- E. 卡注 "Indochina" / Muong -------------------------------------
    "1935.50.3795": dict(
        label_card="", place_card="Indochina",
        form="漆盒（染齿用颜料盒），盒面朱漆描金，盖作圆顶。",
        c1="1 有：地名 Indochina；卡另注“Pänderna（齿）”",
        c2="印度支那，与白族聚居区无关，仅参考",
        c3="不像：白族无染齿之俗，亦无此类漆盒",
        verdict="可判非白族", basis="①", grade="A", note="属体饰（染齿）器具，非服饰"),
    "1935.50.3796": dict(
        label_card="", place_card="Indochina",
        form="漆盒，同 3795 一套；盒内残存黑色颜料。",
        c1="1 有：Indochina", c2="同上", c3="不像：同 3795",
        verdict="可判非白族", basis="①", grade="A", note="体饰器具"),
    "1935.50.3798": dict(
        label_card="", place_card="Indochina",
        form="裙（记录并注“Vay muong”），但馆员另注“更像书皮”（liknar snarare bokomslag）。",
        c1="1 有：Indochina + Vay muong（芒族）", c2="同上",
        c3="无法比：馆员自疑其类属，形制不可靠",
        verdict="可判非白族", basis="①", grade="B",
        note="馆内对器类存疑，见 README“记录质量问题”"),
    "1935.50.3799": dict(
        label_card="", place_card="Indochina",
        form="芒族女裙，麻布（记录 Vay muong hang vai）。",
        c1="1 有：Indochina + Muong", c2="同上",
        c3="不像：麻布裙为芒/泰系统，白族无麻布裙制",
        verdict="可判非白族", basis="①", grade="B", note=""),
    "1935.50.3800": dict(
        label_card="", place_card="Indochina",
        form="黑绸裙，裙腰缀带（记录 Vay muong bang lua）。",
        c1="1 有：Indochina + Muong", c2="同上", c3="不像：同上",
        verdict="可判非白族", basis="①", grade="B", note=""),
    "1935.50.3801": dict(
        label_card="Muong", place_card="Indochina",
        form="腰带/胸带，织锦，纹样作连续几何（记录 That lung muong）。",
        c1="1 有：Muong（芒族）+ Indochina", c2="同上",
        c3="不像：芒族织锦带与白族腰带工艺不同源",
        verdict="可判非白族", basis="①", grade="A", note=""),
    "1935.50.3802": dict(
        label_card="Muong", place_card="Indochina",
        form="女装腰带，织锦（That lung muong）。",
        c1="1 有：Muong", c2="同上", c3="不像：同上",
        verdict="可判非白族", basis="①", grade="A", note=""),
    "1935.50.3803": dict(
        label_card="Muong", place_card="Indochina",
        form="女装腰带（Thak lung muong）；无 ≥400px 影像。",
        c1="1 有：Muong", c2="同上", c3="无法比",
        verdict="可判非白族", basis="①", grade="B", note=""),
    "1935.50.3804": dict(
        label_card="Muong", place_card="Indochina",
        form="女装腰带，织锦（That lung muong）。",
        c1="1 有：Muong", c2="同上", c3="不像：同上",
        verdict="可判非白族", basis="①", grade="A", note=""),
    # ---- F. 安南农妇整套（3829-3842）-------------------------------------
    "1935.50.3829": dict(
        label_card="annamitisk (Nrs 3829-3842)", place_card="Indochina",
        form="头饰/发髻罩（记录作 huvudprydnad，附越南语 Non lien ba bang la gôi）。卡首行写“Nrs 3829-3842 utgöra en annamitisk …dräkt”。",
        c1="1 有：卡注整组为“安南农妇服”（annamitisk）", c2="越南，与白族无关，仅参考",
        c3="不像：安南式头饰与白族头饰无共同部件",
        verdict="可判非白族", basis="①", grade="B", note="整套 14 件，族属由套装注记给出"),
    "1935.50.3831": dict(
        label_card="annamitisk (Nrs 3829-3842)", place_card="Indochina",
        form="黑棉头巾（Khan sa banh den）。",
        c1="1 有：属 3829-3842 安南套", c2="同上", c3="不像：头巾形制无白族对应",
        verdict="可判非白族", basis="①", grade="B", note=""),
    "1935.50.3832": dict(
        label_card="annamitisk (Nrs 3829-3842)", place_card="Indochina",
        form="短袄/上衣（áo cánh krang cô thia，越南语）。",
        c1="1 有：安南套", c2="同上",
        c3="不像：越南式短袄为交领/对襟窄袖，与白族右衽大襟不同",
        verdict="可判非白族", basis="①", grade="B", note=""),
    "1935.50.3833": dict(
        label_card="annamitisk (Nrs 3829-3842)", place_card="Indochina",
        form="胸兜（yếm），三角形，系颈后与腰后。",
        c1="1 有：安南套", c2="同上",
        c3="不像：yếm 胸兜为越南京族标志性内衣，白族无此件",
        verdict="可判非白族", basis="①", grade="B", note=""),
    "1935.50.3834": dict(
        label_card="annamitisk (Nrs 3829-3842)", place_card="Indochina",
        form="黑裤（Quần lang thâm）。",
        c1="1 有：安南套", c2="同上", c3="不像：越式宽裆裤",
        verdict="可判非白族", basis="①", grade="B", note=""),
    "1935.50.3835": dict(
        label_card="annamitisk (Nrs 3829-3842)", place_card="Indochina",
        form="黑绸腰带，长幅（记录 297 cm，Thắt lưng bao dong kiên）。",
        c1="1 有：安南套", c2="同上", c3="不像：长幅缠腰带为越式",
        verdict="可判非白族", basis="①", grade="A", note=""),
    "1935.50.3836": dict(
        label_card="annamitisk (Nrs 3829-3842)", place_card="Indochina",
        form="腰带（Thắt lưng bao dong tiên）。",
        c1="1 有：安南套", c2="同上", c3="不像：同上",
        verdict="可判非白族", basis="①", grade="B", note=""),
    "1935.50.3838": dict(
        label_card="annamitisk (Nrs 3829-3842)", place_card="Indochina",
        form="褐地长衫（áo dài nâu），圆领、贴袋。",
        c1="1 有：安南套", c2="同上",
        c3="不像：áo dài 形制与白族长衫结构不同（窄袖、盘领、贴袋）",
        verdict="可判非白族", basis="①", grade="B", note=""),
    "1935.50.3839": dict(
        label_card="annamitisk (Nrs 3829-3842)", place_card="Indochina",
        form="坎肩（现代记录 väst）；卡面空白。",
        c1="1 有：属 3829-3842 安南套（依据现代记录归类）", c2="同上", c3="无法比：卡无字、无影像",
        verdict="可判非白族", basis="①", grade="B", note="仅凭套装归属，非独立题注"),
    "1935.50.3840": dict(
        label_card="annamitisk (Nrs 3829-3842)", place_card="Indochina",
        form="耳饰一对，银质小坠。",
        c1="1 有：安南套", c2="同上", c3="不像：小坠式与白族耳饰形制不同",
        verdict="可判非白族", basis="①", grade="A", note=""),
    "1935.50.3841": dict(
        label_card="annamitisk (Nrs 3829-3842)", place_card="Indochina",
        form="草/木屐式凉鞋（Guốc），木底，皮/布带。",
        c1="1 有：安南套", c2="同上", c3="不像：木屐为越南常服，白族无",
        verdict="可判非白族", basis="①", grade="A", note=""),
    "1935.50.3842": dict(
        label_card="annamitisk (Nrs 3829-3842)", place_card="Indochina",
        form="草编凉鞋一对，带绊（记录 halmsandaler）。",
        c1="1 有：安南套", c2="同上", c3="不像：同上",
        verdict="可判非白族", basis="①", grade="A", note=""),
    # ---- G. Lo-lo 银饰 ---------------------------------------------------
    "1935.50.3843": dict(
        label_card="Hsi-o Lo-lo", place_card="",
        form="空心银镯，透雕缠枝花，錾刻细纹，表面磨蚀。",
        c1="1 有：族名 Hsi-o Lo-lo",
        c2="无地点，仅参考",
        c3="像：透雕+錾花的空心镯在鹤庆银匠谱系内也有；不像：白族镯以扭丝、素面、活口为多，透雕缠枝者近彝语支",
        verdict="可判非白族", basis="①", grade="A", note=""),
    "1935.50.3844": dict(
        label_card="Hsi-o Lo-lo", place_card="",
        form="银镯，表面镂空，内壁刻三字铭（记录 3 nuki ristat）。",
        c1="1 有：Hsi-o Lo-lo", c2="无地点",
        c3="像：镂空镯白、彝皆有；不像：无扭丝、无活口",
        verdict="可判非白族", basis="①", grade="A", note="铭文未识读"),
    "1935.50.3845": dict(
        label_card="Hsi-o Lo-lo", place_card="",
        form="黄铜镯，带状镂空。",
        c1="1 有：Hsi-o Lo-lo", c2="无地点",
        c3="不像：白族首饰以银为主，铜镯多见于彝/汉日常",
        verdict="可判非白族", basis="①", grade="A", note=""),
    "1935.50.3846": dict(
        label_card="Hsi-o Lo-lo", place_card="",
        form="银链胸饰：链上垂石榴/葫芦形压花坠、心形压花牌、回纹箍筒形铃。",
        c1="1 有：族名 Hsi-o Lo-lo（卡另写“Lo-lo kvinna”）",
        c2="无地点",
        c3="像：长链垂多件压花坠的胸饰，与白族“银三事/银链挂领褂扣”同法；不像：坠形为石榴、筒铃，白族多牙签、耳挖、小铃组合，数目与排布不同",
        verdict="可判非白族", basis="①", grade="A",
        note="形制与白族银链坠部分重合，但排布与坠形不同；族名定案"),
    "1935.50.3847": dict(
        label_card="", place_card="",
        form="细银镯，两端作双手合捧一小环（记录 “utan närmare uppgifter om ursprunget”）。",
        c1="无：卡明言无来源信息",
        c2="无地点",
        c3="像：双手托环的收尾做法在滇西银匠活中亦见；不像：无白族典型扭丝/活口结构，且同类“双手镯”在汉、彝均有",
        verdict="无法判", basis="无", grade="C",
        note="馆方自注来源不明，形制跨族通用"),
}
