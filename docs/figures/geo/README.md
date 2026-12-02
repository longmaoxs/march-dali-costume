# 地理底图数据

画 `branches-map` 用的两份原始几何，只读，不要在别处改。

| 文件 | 内容 | 来源 | 许可 |
|---|---|---|---|
| `dali-counties.json` | 大理州 12 县市行政边界（FeatureCollection，含 adcode / center / centroid） | 阿里 DataV `geo.datav.aliyun.com/areas_v3/bound/532900_full.json` | 数据来自阿里云 DataV.GeoAtlas，使用时保留出处 |
| `erhai-osm.json` | 洱海水面（relation 254433，外环被切成 49 段，需拼接） | OpenStreetMap，经 Overpass API 取 `natural=water` | ODbL，出图必须署名 © OpenStreetMap contributors |

注意：

- DataV 的**乡镇级**（`532901_full.json` 这类）现在返回 403，拿不到乡镇面。所以支系点位是人工标定的乡镇大致位置（见 `../branches-map-points.yaml`），不是乡镇边界。
- 洱海是 relation，`branches_map.py` 里的 `assemble()` 负责把 49 段按端点接成闭环；若 OSM 关系变化导致接不上，会画不出湖，先看 `erhai_ring()` 返回的点数（正常 4,000 余）。
