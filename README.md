# kvasir-polyp-practice

大腸鏡（colonoscopy）影像的息肉（polyp）分割練習，使用 Kvasir-SEG 資料集的傳統影像處理方法。僅供練習，不得用於臨床。

GitHub（public）：<https://github.com/a0988148626-hash/kvasir-polyp-practice>

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25588734.svg)](https://doi.org/10.5281/zenodo.25588734)
（每個 GitHub release 都會由 Zenodo 自動存檔並各自分配一個 DOI；上面這個徽章永遠
指向最新的 release，見 `CHANGELOG.md`／Releases 頁面的版本歷史。這個 repo 目前
正朝 JOSS 投稿的「公開開發滿 6 個月」門檻累積紀錄中，見 `paper/paper.md`。）

含圖表的學習型文章：[`reports/results_explainer.html`](reports/results_explainer.html)
（下載後用瀏覽器開啟）／[線上圖表版](https://claude.ai/artifact/Fj8fLmkU5XyFFeKV4JMVbJ)
（Claude artifact，private，僅限本人開啟）

這是 `spine_screw_practice`（VerSe CT 椎體分割＋螺釘路徑規劃）、`disc-herniation-practice`
（SPIDER MRI 椎間盤特徵＋突出分類）、`hip_joint_practice`（CTPelvic1K CT 骨盆髖臼幾何估計）
之後的第四個同系列練習專案，這次換成完全不同的器官系統與影像模態：**大腸（結腸／直腸），
透過大腸鏡取得的 RGB 彩色影像**——不是 CT／MRI，也不是骨骼或脊椎軟組織，是消化道黏膜表面
的內視鏡影像，方法上也從頭設計。

## 專案定位

跟前三個專案一樣是獨立的影像分割練習，不是臨床工具。這次刻意選擇授權等級比前三個寬鬆一點的
資料集（見下方授權說明），是因為第一輪搜尋其他候選資料集（心臟MRI、腹部多器官CT/MRI、中風
病灶MRI、甲狀腺超音波、視網膜眼底照）大多只找到挑戰說明PDF、授權不明、或第三方轉傳未經驗證
的版本，相較之下 Kvasir-SEG 的官方研究／教育用途條款清楚、資料本身真的可以下載，是三個候選
（NODE21胸部X光、CHAOS腹部CT/MRI、Kvasir-SEG）裡規模最小、風險最低、換模態換得最徹底的一個。

## 資料來源與授權

- **資料集**：Kvasir-SEG — *Kvasir-SEG: A Segmented Polyp Dataset*
  （Jha, D., Smedsrud, P. H., Riegler, M. A., Halvorsen, P., de Lange, T., Johansen, D., &
  Johansen, H. D. (2020). In MultiMedia Modeling (MMM 2020), LNCS vol. 11962, pp. 451-462.
  Springer. <https://doi.org/10.1007/978-3-030-37734-2_37>）
- **內容**：1000 張大腸鏡息肉影像，取自 Kvasir Dataset v2 的 "polyps" 類別，每張配一個像素級
  分割遮罩，由經驗豐富的消化科醫師人工標註並驗證。解析度 332×487 到 1920×1072 不等。
- **官方授權條款**（逐字引用自 <https://datasets.simula.no/kvasir-seg/>「Terms of use」一節）：

  > The use of the Kvasir-SEG dataset is restricted for research and educational purposes.
  > The use of the Kvasir-SEG dataset for commercial purposes is forbidden without prior
  > written permission. For other purposes, contact us (see below). In all documents and
  > publications that use the Kvasir-SEG dataset or report experimental results based on
  > the Kvasir-SEG dataset, a reference to the dataset paper has to be included.

  也就是**研究／教育用途可用，商業用途需另外取得書面授權，引用論文即可**——跟前三個專案的
  CC BY 4.0 全開放不同，這次授權等級較嚴格，上面這段是直接逐字核對官方頁面後的原文，不是
  轉述。

### 下載方式：改用 Hugging Face 鏡像（誠實記錄決策過程）

本來計畫直接從官方網站 `datasets.simula.no` 下載原始的 1000 張影像＋遮罩＋bounding box
JSON，但實際嘗試時被 TLS 連線擋下。用 `openssl s_client -showcerts` 查證後確認是**官方網站
自己的憑證鏈設定有誤**——伺服器送出的中繼憑證鏈（Comodo AAA → USERTrust → Sectigo RSA
Domain Validation）跟它實際的憑證簽發者（Sectigo Public Server Authentication CA DV R36）
對不上，OpenSSL 回報 `Verify return code: 21 (unable to verify the first certificate)`。
這是對方伺服器端的問題，不是本機網路或代理設定的問題，換 CA bundle 或重試都不會解決，而且
我們不會關閉 TLS 驗證去繞過它。

因此改用 Hugging Face 上的鏡像 `MedOtter/KvasirSEG`
（<https://huggingface.co/datasets/MedOtter/KvasirSEG>）。這個鏡像的 README 逐字引用了上面
那段官方條款原文（核對過確實跟官方頁面文字一致，不是鏡像上傳者自己加料的授權聲稱），但有
兩點跟官方原始釋出不同，誠實記錄：

1. **切割方式不同**：鏡像提供的是上傳者自訂的 800/100/100 train/val/test 切分（稱為
   "ESFPNet cut"），不是官方原始的 1000 張無切分影像＋bounding box JSON。這個切分邊界是
   鏡像作者定的，不是我們從官方逐張名單重新切的。
2. **遮罩格式**：鏡像說明寫「masks binarised to ids 0/1」，實際下載後用 `np.unique()` 核對
   確認遮罩像素值真的是 `{0, 1}`，不是常見的 `{0, 255}`——這個發現後來救了一次真正的 bug
   （見下方「方法設計」）。

下載後驗證：1000 張影像＋1000 張遮罩（800 train／100 val／100 test），解析度分布跟論文
描述的 332×487～1920×1072 一致。

## 方法設計：傳統影像處理（不碰深度學習）

延續系列「先用站得住腳的經典方法打底」的風格，這次完全不訓練神經網路。

### 第一次嘗試：CIELAB a 通道全域門檻（v1，已放棄）

最初想法：息肉在大腸鏡影像裡通常比周圍黏膜更偏紅／飽和，所以把 RGB 轉成 CIELAB，對 `a`
通道（綠↔紅）做 Otsu 門檻，`a` 值較高（偏紅）的區域判為息肉。

**實測發現這個想法幾乎不成立**：抽查前 10 張訓練影像，`pred_area_frac`（判定為息肉的像素
比例）落在 **60.9%～83.5%**，而真實遮罩的 `gt_area_frac` 只有個位數到三成多——這個方法幾乎
把整張影像都判成息肉。原因是大腸鏡影像**整個視野本身就是偏紅／粉紅的黏膜組織**，單一通道的
全域門檻幾乎沒有鑑別力，不是息肉本身特別紅，而是黏膜背景也紅。這是在寫批次評估、比對
`pred_area_frac` 和 `gt_area_frac` 時發現的，不是肉眼看出來的。

**除錯過程中的另一個發現**：一開始 `gt_area_frac` 全部顯示 0.0000，一度以為遮罩檔案是空的
或下載壞了。用 `np.unique()` 直接檢查遮罩像素值，才發現鏡像的遮罩是 `{0, 1}` 二值（不是
`{0, 255}`），原本寫的 `mask > 127` 門檻永遠不會觸發。這跟 hip_joint_practice 當初踩到的
cross-product 符號 bug 是同一類教訓：**先用最小的程式碼核對資料本身的實際格式，再寫判讀
邏輯**，不要假設常見慣例一定成立。

### 第二次嘗試：逐張自適應邊界對比門檻（v2，目前方法）

既然全域單通道門檻對這類影像沒有鑑別力，改成**逐張影像自己估計背景色**：取每張影像最外圈
約 4% 邊界的像素，算出它們在 CIELAB 空間的平均色（當作這張影像自己的「背景黏膜色」參考值），
再對每個像素計算它與這個背景色的 CIELAB 歐氏距離，對這個距離圖做 Otsu 門檻，取門檻以上的
最大連通元件當作息肉遮罩（含形態學清理：移除小物件、補小洞、閉運算）。

這個做法比 v1 好的地方：門檻的「參考色」跟「切割點」都是逐張自適應，不是假設所有影像共用
同一個全域標準。抽查前 15 張訓練影像，dice 分布從 0（完全沒抓到，3 張）到 0.71（抓得還不錯）
都有，比 v1 清楚的「幾乎都判成息肉」好一些，但仍然很不穩定。

## 驗證結果（全部 1000 張影像，誠實記錄）

| 指標 | Mean | Median |
|---|---|---|
| Dice | 0.382 | 0.348 |
| IoU | 0.273 | 0.211 |
| Precision | 0.304 | 0.220 |
| Recall | 0.800 | 0.931 |

三個 split（train/val/test）的 dice／IoU 幾乎一致（mean dice 0.379～0.394），沒有看到
切分邊界造成的異常落差。

**誠實解讀**：

- **Recall 很高（median 0.93）、precision 很低（mean 0.30）**：代表這個方法傾向判定一大片
  區域為息肉，雖然通常真的蓋到息肉本身（所以 recall 高），但也連帶框進大量不是息肉的組織
  （所以 precision 低）。`pred_area_frac` 平均 42.5%，遠高於典型息肉實際占比，呼應前面
  v1→v2 的核心問題：**這個方法擅長「找出跟背景不一樣的區域」，不擅長「精準畫出息肉邊界」**。
- **8.1% 的影像完全沒抓到**（dice = 0）：最大連通元件選到的是別的東西（常見原因推測是鏡頭
  反光高光區或視野邊緣的皺褶，這兩者都可能跟黏膜背景色差異很大，但已經沒有時間逐張人工比對
  驗證這個推測，誠實標記為「推測、未逐一確認」，不是確定的根因）。
- **息肉面積跟 dice 正相關**（相關係數 0.71）：息肉越大，這個方法表現越好；息肉越小，越容易
  被整體性的大範圍判定淹沒。這點跟方法本身「找大塊色差區域」的性質一致。
- **跟文獻比較，差距很大**：公開文獻上用深度學習方法（U-Net 變體、PraNet、較新的
  DUCK-Net／EffiSegNet 等）在 Kvasir-SEG 上報告的 Dice 多半落在 0.78～0.95 之間（不同論文的
  訓練/測試協定不完全一致，數字不能逐一直接比較，但量級差異很清楚）。這次的傳統方法 mean
  dice 僅 0.38，遠低於這個範圍——**這是預期中的落差，不是這個練習要證明傳統方法能贏過深度
  學習**，而是誠實記錄「不訓練模型、只用幾何/色彩特徵」這條路線在這個任務上的真實上限，跟
  disc 專案的規則式門檻 baseline（accuracy 0.26、specificity 0.237，幾乎沒有臨床篩檢價值）
  是同一種誠實記錄精神。

## 限制

- 這個方法完全沒有用到任何學習到的特徵，純粹幾何/色彩啟發式，不該被當作任何形式的診斷輔助。
- 最大連通元件的選取方式假設息肉是畫面中最大的「異常」色塊，當反光或皺褶比息肉本身更顯眼時
  會直接選錯（8.1%完全沒抓到的案例可能就是如此，但如前所述未逐一驗證根因）。
- 邊界背景色估計假設影像邊緣是正常黏膜，在息肉本身佔滿大部分畫面、或邊緣剛好有反光/器械的
  情況下這個假設會失效。
- 使用的是 Hugging Face 第三方鏡像的 800/100/100 切分，不是官方原始的未切分 1000 張；如果
  未來官方網站的憑證問題修復，可以重新核對鏡像切分跟官方名單是否完全對應（目前未逐張核對
  檔名/病患層級，只核對了總數與解析度分布）。

## 使用方式

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# 下載資料（見上方「下載方式」說明：改用 Hugging Face 鏡像，非官方原站）
.venv/bin/python scripts/download_kvasir_seg.py data/raw

# 跑批次分割評估，輸出每張影像的 dice/iou/precision/recall
.venv/bin/python batch_run.py data/raw outputs/batch_results.csv

# 跑單元測試
.venv/bin/python -m pytest tests/ -v
```

## 資料夾結構

```
kvasir-polyp-practice/
├── README.md
├── LICENSE                       MIT（本專案程式碼，不含資料集本身）
├── requirements.txt
├── .gitignore                    排除 .venv/、data/raw/、outputs/
├── src/
│   ├── segment.py                border_contrast_threshold：v2 自適應邊界對比分割
│   └── metrics.py                dice、iou、precision_recall
├── scripts/
│   └── download_kvasir_seg.py    從 Hugging Face 鏡像下載並還原成 PNG 檔
├── batch_run.py                  跑全部 1000 張影像，輸出 outputs/batch_results.csv
├── tests/
│   ├── test_metrics.py
│   └── test_segment.py
├── data/raw/                     下載的影像/遮罩（不進版控）
└── outputs/                      批次結果 CSV（不進版控，可重跑產生）
```
