# 地理底图数据

画 `branches-map` 用的两份原始几何，只读，不要在别处改。

| 文件 | 内容 | 来源 | 许可 |
|---|---|---|---|
| `dali-counties.json` | 大理州 12 县市行政边界（FeatureCollection，含 adcode / center / centroid） | 阿里 DataV `geo.datav.aliyun.com/areas_v3/bound/532900_full.json` | 数据来自阿里云 DataV.GeoAtlas，使用时保留出处 |
| `neighbor-530721.json` | 玉龙纳西族自治县（丽江）边界，只用于画州外邻区浅底 | 阿里 DataV `areas_v3/bound/530721.json` | 同上 |
| `neighbor-530722.json` | 永胜县（丽江）边界，仅作邻区方位浅底（永胜不属大理，无白族支系条目） | 阿里 DataV `areas_v3/bound/530722.json` | 同上 |
| `neighbor-533325.json` | 兰坪白族普米族自治县（怒江）边界 | 阿里 DataV `areas_v3/bound/533325.json` | 同上 |
| `neighbor-530502.json` | 保山市隆阳区边界 | 阿里 DataV `areas_v3/bound/530502.json` | 同上 |
| `erhai-osm.json` | 洱海水面（relation 254433，外环被切成 49 段，需拼接） | OpenStreetMap，经 Overpass API 取 `natural=water` | ODbL，出图必须署名 © OpenStreetMap contributors |

注意：

- DataV 的**乡镇级**（`532901_full.json` 这类）现在返回 403，拿不到乡镇面。所以支系点位不是乡镇面，而是**乡镇／县城驻地坐标**（见 `../branches-map-points.yaml`）。
- 点位坐标取自 **OSM 地名节点**（`place=town/village`，经 Overpass 查询，schema 见 `system/tools/branches_map.py` 头部注释），精度约 1 km；`--check` 会校验每个点是否落在其所属县界内（含州外三支落在邻县界内）。
- 三份 `neighbor-*.json` 只画浅底与虚线界，用来交代州外三支的方向，不参与面积/人口统计。邻区面积远大于本州，出图时用 `clipPath` 裁进画框。
- 洱海是 relation，`branches_map.py` 里的 `assemble()` 负责把 49 段按端点接成闭环；若 OSM 关系变化导致接不上，会画不出湖，先看 `erhai_ring()` 返回的点数（正常 4,000 余）。
