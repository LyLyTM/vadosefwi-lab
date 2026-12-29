# vadosefwi-lab

Mô hình đồ chơi số học chính xác (exact `Fraction`, thư viện chuẩn
Python thuần) quanh các con số headline của bài báo đảo ngược dạng
sóng đầy đủ (FWI) kết hợp địa chấn + GPR ước lượng độ rỗng và hàm
lượng nước thể tích vùng vadose — và các con số đó thực ra nói được
tới đâu.

## Nguồn

Chỉ đọc abstract của arXiv:2612.40232, *Estimating Vadose-Zone
Porosity and Volumetric Water Content Using Implicit Joint Full
Waveform Inversion of Seismic and GPR Data* (Lei Liu, Chao Song,
Hang Geng, Jing Li, Cai Liu; nộp 24/12/2026):

- GPR bề mặt đơn độc cho nghiệm không duy nhất; đảo ngược thạch vật
  lý truyền thống cần quan hệ thực nghiệm hiệu chuẩn từ mẫu đất.
- FWI kết hợp ẩn (implicit): sóng mặt địa chấn nhạy với độ cứng khung
  đất (liên quan độ rỗng φ), GPR đáp ứng chủ yếu với hàm lượng nước
  thể tích θ qua hằng số điện môi. **Hai mạng nơ-ron độc lập** biểu
  diễn liên tục φ và độ bão hoà S, đánh giá trực tiếp trên lưới địa
  chấn/GPR độ phân giải khác nhau.
- **Bảy hệ số thạch vật lý** không chắc chắn được ước lượng đồng thời
  trong lúc đảo ngược. Loss L2 chuẩn hoá được thay bằng MS-SSIM.
- Với hệ số chính xác, phương pháp cải thiện đáng kể độ chính xác θ
  so với FWI kết hợp truyền thống trên mô hình tổng hợp phức tạp.
  Ngay cả khi **cả bảy hệ số bị lệch khởi tạo ±20%**, nó vẫn thắng
  FWI truyền thống dùng hệ số chính xác ở θ và độ dẫn điện khối,
  hé lộ tính đa nghiệm (equifinality) giữa số mũ Archie và độ bão hoà.
- Thử nghiệm tổng hợp + thực địa Rheinstetten, Đức.

Abstract **không nêu một con số sai số nào**. Lab này không tái lập
mô hình, dữ liệu hay số đo của bài báo. Hằng số đồ chơi kiểu sách
giáo khoa (căn hằng số điện môi rắn/khí/nước = 2/1/9 trong CRIM, hệ
số Archie = 1) được ghi rõ là đầu vào đồ chơi; mọi thứ ngoài các số
headline trên là hình thức hoá tự dựng.

## Phát hiện chính (kiểm chứng bằng test + benchmark)

- **±20% trên bảy hệ số không triệt tiêu nhau — nó nhân lên, và lệch
  một phía ngay cả khi dấu cân bằng.** Chuỗi nhân đồ chơi: cả bảy
  cùng +20% cho (6/5)⁷ = 279936/78125 ≈ **3,583**; cả bảy cùng −20%
  cho (4/5)⁷ ≈ **0,210**; tỉ lệ hai đầu đúng 2187/128 ≈ **17,1×**.
  Vì mỗi cặp (+20%, −20%) nhân thành 24/25 < 1, cấu hình cân bằng
  nhất vẫn không về 1: 3 dương/4 âm cho 0,708, 4 dương/3 âm cho
  1,062 — không có cách gán dấu nào cho tích nằm trong [0,71; 1,06]
  ngoài hai cấu hình đó. Nếu dấu ngẫu nhiên: P(cả bảy cùng dấu) =
  1/64, P(ít nhất sáu dấu trùng nhau) = 1/8, E|#dương − #âm| =
  35/16 ≈ 2,19. "Lệch ±20%" vì thế là một khoảng bất định nhân
  17 lần, không phải "sai số 20%".
- **θ = φ·S là một hyperbol suy biến, không phải một điểm.** Cùng
  θ = 3/20 = 0,15 đến từ (φ, S) = (1/5, 3/4), (3/10, 1/2), (2/5,
  3/8), (1/2, 3/10) — đất chặt gần bão hoà và đất xốp khô vừa cho
  cùng hàm lượng nước. Census lưới φ, S bước 1/20: 400 cặp chỉ cho
  152 giá trị θ phân biệt, tối đa 8 cặp lưới trùng một θ. Sai số
  nhân lên: φ và S cùng +10% thì θ +21/100; ngược dấu thì chỉ
  −1/100 — tương quan dấu của sai số quan trọng hơn độ lớn từng
  phần (phương sai sai số tương đối: ρ = −1 cho 0, ρ = 0 cho 1/50,
  ρ = +1 cho 1/25 với σ = 1/10 mỗi phần). Sai số θ = 3/100 trên cột
  đất 2 m là **60 mm** nước trữ — cỡ một trận mưa lớn, nên "θ chính
  xác hơn" cần con số tuyệt đối mới quy ra được trữ lượng/bổ cập
  nước ngầm.
- **Equifinality Archie là chính xác, không phải gần đúng.** Với
  luật đồ chơi σ = σ_w·φ^m·S^n tại φ = 1/4, S = 1/2: σ/σ_w =
  2^−(2m+n), nên (m, n) = (0, 6), (1, 4), (2, 2), (3, 0) cho **cùng**
  σ/σ_w = 1/64 đúng tuyệt đối. Độ dẫn điện khối đơn độc không phân
  biệt được các cặp này; chỉ dữ liệu thứ hai (địa chấn/GPR) hoặc
  prior mới phá được suy biến — đúng điều abstract báo cáo.
- **Lệch 20% trên số mũ không phải lệch 20% trên độ dẫn.** Nhân tử
  σ khi m lệch +20% là φ^(m/5): φ = 3/10, m = 2 cho **0,618**
  (−38%); φ = 1/10, m = 2 cho **0,398** (−60%); φ = 1/2, m = 1 cho
  0,871. Census φ ∈ {1/10…6/10} × m ∈ {1, 2, 3}: **12/18 ô** dịch σ
  hơn 25%. Đất càng chặt (φ nhỏ) càng khuếch đại lệch số mũ — và để
  giữ σ không đổi khi m: 2 → 12/5, độ bão hoà suy ra phải nhảy
  S = 0,500 → 0,636 (φ = 3/10) hay 0,660 (φ = 1/4): sai số hệ số
  hoá trang thành sai số bão hoà, đúng cơ chế equifinality.
- **GPR đơn độc nhìn thấy đúng một tổ hợp tuyến tính.** CRIM đồ chơi:
  √ε = 2 − φ + 8θ. Cùng √ε = 29/10: giả định φ = 1/10 cho θ = 1/8,
  φ = 3/10 cho θ = 3/20, φ = 1/2 cho θ = 7/40. Bất định φ rộng 2/5
  truyền thành bất định θ đúng 1/20 — hệ số 1/8 là "đòn bẩy" của
  nước (√ε nước = 9) so với khung. Jacobian đồ chơi của hệ kết hợp
  (địa chấn thấy φ, GPR thấy −φ + 8θ) có định thức 8a với a là độ
  nhạy địa chấn theo φ: tính duy nhất của nghiệm kết hợp tỉ lệ
  thẳng với độ nhạy đó, và sụp đúng khi a = 0.
- **MS-SSIM và L2 phạt lệch biên độ ±20% khác nhau về cấu trúc.**
  L2 chuẩn hoá: cả a = 6/5 lẫn a = 4/5 đều cho đúng 1/25. Thành
  phần luminance của SSIM: 1 − 2a/(1+a²) cho 1/61 khi thừa biên độ
  và 1/41 khi thiếu — thiếu biên độ bị phạt nặng hơn thừa đúng
  61/41 ≈ 1,49×. Lệch pha thuần: L2 = 2 − 2cos, SSIM structure =
  cos; tại pha 0,5 rad L2 = 0,245 trong khi structure còn 0,878.
  Đổi loss vì thế đổi cả hình học của mặt sai số, không chỉ thang đo.
- **Bảy hệ số là phần nhỏ xíu của bài toán đếm.** Lưới 100×50: ẩn số
  = 2 trường × 5000 ô + 7 = 10007, bảy hệ số chỉ chiếm 7/10007 ≈
  0,07%. Ước lượng đồng thời chúng rẻ về đếm; khó khăn thật nằm ở
  suy biến của 10000 ẩn trường còn lại, nơi prior/độ trơn của biểu
  diễn nơ-ron gánh phần việc — abstract không định lượng phần này.
- **Headline "lệch mà vẫn thắng chính xác" là một bất đẳng thức,
  không phải một độ lớn.** Nó chỉ nói err_mới(khởi tạo lệch) <
  err_truyền thống(hệ số chính xác) cho θ và σ khối. Không suy ra
  được sai số dư của phương pháp mới nhỏ tới đâu, cũng không suy ra
  được phương pháp truyền thống tệ tới đâu; cả hai cần con số mà
  abstract không cho.

## Chạy

```bash
python3 -m unittest discover -s tests   # 19 test
python3 benchmarks/bench.py             # 8 bảng census
```

Thư viện chuẩn thuần, không phụ thuộc ngoài.

## English summary

Exact-arithmetic toy models around arXiv:2612.40232 (implicit joint
seismic + GPR full-waveform inversion for vadose-zone porosity and
water content; abstract only). Findings: seven ±20% coefficient
biases multiply to a 17.1× range and never cancel even with balanced
signs; θ = φ·S is a degeneracy hyperbola (8 grid pairs share one θ);
Archie equifinality is exact at φ=1/4, S=1/2 ((m,n) = (0,6), (1,4),
(2,2), (3,0) all give σ/σ_w = 1/64); a +20% exponent bias moves
conductivity by φ^(m/5) — −38% at φ=0.3, m=2, with 12/18 census cells
shifting σ by >25%; CRIM toy GPR sees only 2 − φ + 8θ, so φ
uncertainty leaks into θ at exactly 1/8 rate; SSIM luminance punishes
−20% amplitude 61/41× harder than +20% while L2 is symmetric; the
seven coefficients are 7/10007 of the unknowns on a 100×50 grid; and
"biased beats exact" is an inequality with no magnitude attached.
19 tests, 8 benchmark tables, standard library only.
