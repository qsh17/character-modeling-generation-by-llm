'use strict';
const seriesRoot='series/';
const assetDir=c=>c.series?seriesRoot+c.stem+'/':'cases/'+c.slug+'/';
const seriesOptions=[
  {
    "key": "gpt-6.1-sol",
    "title": "GPT-6.1-Sol"
  },
  {
    "key": "gpt-6.2-astra",
    "title": "GPT-6.2-Astra"
  },
  {
    "key": "gpt-6.2-sol",
    "title": "GPT-6.2-Sol"
  },
  {
    "key": "gpt-6.3",
    "title": "GPT-6.3 Astra"
  }
];
const seriesCases=[
  {
    "id": "01",
    "slug": "rig-01-dragon-swordsman",
    "stem": "01-dragon-swordsman",
    "name": "龙首剑客",
    "series": true,
    "pair": [
      {
        "ok": true,
        "status": "成品",
        "triangles": 597540,
        "bones": 150,
        "materials": 2,
        "images": 3,
        "seconds": 3315.058,
        "late": false,
        "note": "历史作品，记录整轮墙钟用时。"
      },
      {
        "ok": true,
        "status": "成品",
        "triangles": 481036,
        "bones": 93,
        "materials": 27,
        "images": 58,
        "seconds": 2598.451,
        "late": false,
        "note": "历史作品，记录整轮墙钟用时。"
      },
      {
        "ok": true,
        "status": "成品",
        "triangles": 552766,
        "bones": 142,
        "materials": 29,
        "images": 40,
        "seconds": 2751.873,
        "late": false,
        "note": "历史作品，记录整轮墙钟用时。"
      },
      {
        "ok": true,
        "status": "成品",
        "triangles": 541380,
        "bones": 99,
        "materials": 28,
        "images": 28,
        "seconds": 1577.563,
        "late": false,
        "historic": true,
        "note": "原展厅 12 Ivory Tempest，原画 SHA-256 一致。历史作品，推理强度为 ultra，未设相同的 45 分钟有效预算。"
      }
    ]
  },
  {
    "id": "02",
    "slug": "rig-02-cinder-warden",
    "stem": "02-cinder-warden",
    "name": "火焰守卫",
    "series": true,
    "pair": [
      {
        "ok": true,
        "status": "成品",
        "triangles": 229000,
        "bones": 40,
        "materials": 12,
        "images": 7,
        "seconds": 2602.82,
        "late": false,
        "note": "大拳以刚性部件为主，火焰呈条带状。面甲与指节细节简化。检出 289 个零面积三角形，薄片和火焰尖端需复查 UV。"
      },
      {
        "ok": true,
        "status": "成品",
        "triangles": 134708,
        "bones": 76,
        "materials": 20,
        "images": 26,
        "seconds": 2579.97,
        "late": false,
        "note": "侧视尾焰偏薄，拳甲磨损与分层仍有差异。披巾与火舌尖端有拉伸。试渲后按剩余预算统一输出 15 fps 全圈。"
      },
      {
        "ok": true,
        "status": "成品",
        "triangles": 296458,
        "bones": 64,
        "materials": 17,
        "images": 7,
        "seconds": 2418.56,
        "late": false,
        "note": "首次预览因辉光节点接口报错，工程检查又发现贴图路径问题，均重试。火尾细丝简化，第一套 UV 有折叠。120 个原生视角编码为 240 帧。"
      },
      {
        "ok": true,
        "status": "成品",
        "triangles": 301264,
        "bones": 88,
        "materials": 26,
        "images": 24,
        "seconds": 2187.655,
        "late": false,
        "historic": true,
        "note": "历史作品，推理强度为 max，未设相同的 45 分钟有效预算。"
      }
    ]
  },
  {
    "id": "03",
    "slug": "rig-03-nocturne",
    "stem": "03-nocturne",
    "name": "蝶翼长袍",
    "series": true,
    "pair": [
      {
        "ok": true,
        "status": "成品",
        "triangles": 137396,
        "bones": 30,
        "materials": 14,
        "images": 4,
        "seconds": 1933.7,
        "late": false,
        "note": "翼膜偏平，羽领和甲片刺绣简化。四轮回看修正遮挡。UV 密度仍有差异。"
      },
      {
        "ok": true,
        "status": "成品",
        "triangles": 233248,
        "bones": 38,
        "materials": 22,
        "images": 5,
        "seconds": 2037.33,
        "late": false,
        "note": "羽领、翼面鳞粉和长袍花绣细节简化。初次里衬朝向和包边 UV 已回看修正。成片为 120 个原生视角。"
      },
      {
        "ok": true,
        "status": "成品",
        "triangles": 320292,
        "bones": 50,
        "materials": 35,
        "images": 18,
        "seconds": 2357.59,
        "late": false,
        "note": "翼纹和长袍配饰层次较多，正面触角、后摆外扩。斜侧视角可见面甲与头壳之间的空隙。"
      },
      {
        "ok": true,
        "status": "成品",
        "triangles": 235374,
        "bones": 77,
        "materials": 45,
        "images": 28,
        "seconds": 1497.466,
        "late": false,
        "historic": true,
        "note": "历史作品，推理强度为 ultra，未设相同的 45 分钟有效预算。"
      }
    ]
  },
  {
    "id": "04",
    "slug": "rig-04-kilnsmith",
    "stem": "04-kilnsmith",
    "name": "四臂锻造师",
    "series": true,
    "pair": [
      {
        "ok": true,
        "status": "成品",
        "triangles": 122768,
        "bones": 43,
        "materials": 10,
        "images": 16,
        "seconds": 2145.97,
        "late": false,
        "note": "转轴调整后静姿偏差小于 0.000002。底色纹理所用 UV 有大量三角形压成点或线，需优先复查贴图。角和裂纹较简化，围裙无布料模拟。"
      },
      {
        "ok": true,
        "status": "成品",
        "triangles": 88756,
        "bones": 52,
        "materials": 20,
        "images": 12,
        "seconds": 2206.51,
        "late": false,
        "note": "工具随握持手移动。小手和小腿偏细，指节与岩甲裂纹更规整。调整取景后整圈保留全身。"
      },
      {
        "ok": true,
        "status": "成品",
        "triangles": 105790,
        "bones": 92,
        "materials": 26,
        "images": 42,
        "seconds": 1880.84,
        "late": false,
        "note": "四手均布置关节，重导入回看后围裙已调整。左拳和前臂体量偏小，带扣内缘第一套 UV 有 16 个零面积三角形。"
      },
      {
        "ok": true,
        "status": "成品",
        "triangles": 197126,
        "bones": 87,
        "materials": 18,
        "images": 2,
        "seconds": 1477.533,
        "late": false,
        "historic": true,
        "note": "历史作品，推理强度为 ultra，未设相同的 45 分钟有效预算。"
      }
    ]
  },
  {
    "id": "05",
    "slug": "rig-05-tide-navigator",
    "stem": "05-tide-navigator",
    "name": "水尾航海家",
    "series": true,
    "pair": [
      {
        "ok": true,
        "status": "成品",
        "triangles": 190166,
        "bones": 29,
        "materials": 13,
        "images": 10,
        "seconds": 1736.54,
        "late": false,
        "note": "水体偏实体彩绘，头冠和尾鳍的细丝简化。披风没有布料模拟，骨骼仅验证小幅转动。"
      },
      {
        "ok": true,
        "status": "成品",
        "triangles": 166808,
        "bones": 46,
        "materials": 20,
        "images": 18,
        "seconds": 2411.83,
        "late": false,
        "note": "尾鳍做过 UV 回归，肩带截断已修正。水体用不透明的焦散纹理表现，面甲分片和披风破边简化。"
      },
      {
        "ok": true,
        "status": "成品",
        "triangles": 334442,
        "bones": 53,
        "materials": 17,
        "images": 9,
        "seconds": 2450.55,
        "late": false,
        "note": "UV 图块占用检查曾触发错误，重建后主水体为连续表面。肩部 UV 仍有局部拉伸，背带与披风相叠。"
      },
      {
        "ok": true,
        "status": "成品",
        "triangles": 399956,
        "bones": 95,
        "materials": 26,
        "images": 29,
        "seconds": 1338.5,
        "late": false,
        "historic": true,
        "note": "历史作品，推理强度为 ultra，未设相同的 45 分钟有效预算。"
      }
    ]
  },
  {
    "id": "06",
    "slug": "rig-06-rook",
    "stem": "06-rook",
    "name": "双翼鸟人",
    "series": true,
    "pair": [
      {
        "ok": true,
        "status": "成品",
        "triangles": 137748,
        "bones": 28,
        "materials": 24,
        "images": 18,
        "seconds": 2416.96,
        "late": false,
        "note": "手部尚非连续拓扑，局部 UV 密度不均。自然翼略规整，机械翼背面和头部姿态仍与原画有差异。统一以 12 fps 从头渲染成片。"
      },
      {
        "ok": true,
        "status": "成品",
        "triangles": 159652,
        "bones": 49,
        "materials": 31,
        "images": 23,
        "seconds": 2421.27,
        "late": false,
        "note": "肩带与带扣做过跟随调整。羽列、衣褶和金属磨损偏规整。构建时机械翼盖板变量名出错，修复后重跑。"
      },
      {
        "ok": true,
        "status": "成品",
        "triangles": 327480,
        "bones": 59,
        "materials": 37,
        "images": 24,
        "seconds": 2700.42,
        "late": true,
        "note": "初版摆姿出现前臂、鞋甲和趾爪脱离。修正权重后重新回读并全片重渲，静态模型按时交付，视频按记录起点超 0.42 秒。羽层侧视有间隙。"
      },
      {
        "ok": true,
        "status": "成品",
        "triangles": 712050,
        "bones": 60,
        "materials": 44,
        "images": 50,
        "seconds": 1342.195,
        "late": false,
        "historic": true,
        "note": "历史作品，推理强度为 ultra，未设相同的 45 分钟有效预算。"
      }
    ]
  }
];
const orbitDir=(c,key)=>'cases/'+(c.series&&key==='gpt-6.3'?(c.id==='01'?'12-ivory-tempest':c.stem):c.slug)+'/'+key+'/';
