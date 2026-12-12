# SkyInspect – Đề xuất đề tài

## 3.1. Tên đề tài

### 3.1.1. Tiếng Anh

SkyInspect – A Drone-Based System for Detecting and Reporting Building Wall Defects with Local RAG-Enhanced LLM Inference

### 3.1.2. Tiếng Việt

SkyInspect – Hệ Thống Phát Hiện và Báo Cáo Khuyết Tật Tường Công Trình Từ Ảnh Drone Với LLM Cục Bộ Tăng Cường Truy Xuất (RAG)

## 3.2. Nội dung đề xuất chính (bao gồm kết quả và sản phẩm)

### a) Bối cảnh

Việc kiểm tra mặt ngoài công trình để phát hiện vết nứt, ẩm/thấm nước và bong tróc sơn hiện vẫn chủ yếu được thực hiện thủ công. Người kiểm tra phải sử dụng giàn giáo, dây treo hoặc thiết bị nâng, khiến quá trình kiểm tra tốn thời gian, chi phí và tiềm ẩn nguy hiểm. Kết quả thường được ghi chép dưới dạng văn bản tự do nên khó đối chiếu giữa các lần kiểm tra. Drone thương mại giúp thu thập ảnh tường có độ phân giải cao thuận tiện và an toàn hơn. Tuy nhiên, ảnh chụp chưa phải là hồ sơ kiểm tra: vẫn cần xác định khuyết tật, vị trí trên tường, mức độ nghiêm trọng và lập báo cáo.

Việc sử dụng mô hình ngôn ngữ lớn (LLM) để lập báo cáo đặt ra các vấn đề tương tự nghiên cứu liên quan của nhóm về quản lý nhà kính tự động bằng suy luận cục bộ kết hợp RAG: (1) kiến thức tĩnh được lưu trong tham số mô hình không phản ánh dữ liệu kiểm tra hiện tại hoặc lịch sử kiểm tra riêng của tổ chức; (2) hiện tượng mô hình tạo thông tin không có căn cứ tiềm ẩn rủi ro trong lĩnh vực liên quan đến an toàn; (3) gửi ảnh công trình và kết quả kiểm tra đến API đám mây phát sinh chi phí định kỳ, phụ thuộc kết nối và lo ngại về quyền riêng tư. Sinh nội dung tăng cường truy xuất (Retrieval-Augmented Generation – RAG) giúp đầu ra dựa trên kho tri thức bên ngoài có thể cập nhật theo thời gian. Suy luận cục bộ bằng mô hình nhỏ đã lượng tử hóa giúp giữ dữ liệu trên phần cứng sẵn có của đơn vị vận hành.

SkyInspect được xác định là đề tài kỹ thuật phần mềm, không phải đề tài chế tạo drone. Nhóm mua một drone thương mại từ một nhà cung cấp và sử dụng phần mềm điều khiển bay có sẵn của hãng để bay, ổn định thiết bị, cảm nhận vật cản và điều khiển camera/gimbal. Nhóm không phát triển phần cứng drone, firmware điều khiển bay hoặc ứng dụng điều khiển mặt đất. Phạm vi thực hiện bắt đầu sau chuyến bay: xây dựng backend và hệ thống lưu trữ, lớp AI gồm phát hiện khuyết tật và quy trình RAG cục bộ để lập báo cáo, cùng bảng điều khiển web chuyển ảnh drone thô thành hồ sơ và báo cáo kiểm tra có thể truy vết.

Phần nghiên cứu kế thừa kiến trúc của bài báo liên quan: Qwen 2.5:3B chạy qua Ollama, cơ sở dữ liệu vector ChromaDB cục bộ và mô hình nhúng bge-m3 trên một GPU phổ thông. Nghiên cứu đánh giá liệu thiết kế gồm câu lệnh có cấu trúc, truy xuất top-k, cơ chế dự phòng theo ngưỡng độ tin cậy và kiểm tra hợp lệ trước khi lưu có tạo được đánh giá khuyết tật tường có căn cứ và có thể kiểm tra lại hay không. Kết quả được định hướng là hệ thống nguyên mẫu hỗ trợ quyết định cho kỹ sư kiểm tra, không thay thế hoạt động kiểm định chính thức.

### b) Giải pháp đề xuất

- Mua một drone thương mại; mẫu thiết bị được thống nhất với giảng viên hướng dẫn dựa trên độ phân giải/khả năng thu phóng của camera, thời gian bay, cảm nhận vật cản và định dạng xuất ảnh/nhật ký bay. Vận hành bằng phần mềm của hãng theo quy trình chụp được tài liệu hóa, gồm khoảng cách đến tường, độ chồng lấp ảnh, góc camera và điều kiện ánh sáng. Không phát triển phần cứng, firmware hoặc ứng dụng điều khiển mặt đất riêng.
- Xây dựng dịch vụ backend và lưu trữ bằng Python FastAPI, PostgreSQL, lưu trữ đối tượng tương thích S3 và hàng đợi tác vụ bất đồng bộ. Dịch vụ tiếp nhận ảnh drone cùng siêu dữ liệu EXIF/XMP và nhật ký bay xuất từ thiết bị nếu có; quản lý công trình, tường và đợt kiểm tra; cung cấp REST API có tài liệu, xác thực JWT và phân quyền theo vai trò.
- Xây dựng dịch vụ AI phát hiện khuyết tật bằng mô hình phát hiện hoặc phân đoạn thuộc họ YOLO, nhằm xác định vết nứt, ẩm/thấm nước và bong tróc sơn; ước tính kích thước và ánh xạ từng khuyết tật lên vị trí trên tường.
- Xây dựng quy trình lập báo cáo RAG cục bộ: mỗi kết quả phát hiện hợp lệ được chuyển thành văn bản có cấu trúc, tạo vector nhúng bằng bge-m3 và dùng để truy xuất top-k = 5 hồ sơ lịch sử đã xác minh và đoạn hướng dẫn tương đồng nhất từ ChromaDB. Qwen 2.5:3B lượng tử hóa Q4_K_M chạy qua Ollama trả về các trường REASONING (lập luận), SEVERITY (mức độ nghiêm trọng), RECOMMENDATION (khuyến nghị) và CONFIDENCE (độ tin cậy) theo cấu trúc cố định. Đầu ra sai định dạng hoặc có độ tin cậy dưới ngưỡng τ = 0,70 sẽ kích hoạt phương án dự phòng thận trọng và yêu cầu con người xem xét. Các quy tắc xác định mức độ nghiêm trọng chạy độc lập với LLM; chỉ bản ghi đã được kiểm tra hợp lệ mới được ghi trở lại kho tri thức.
- Xây dựng bảng điều khiển web để người vận hành tải lên và gán dữ liệu drone; người kiểm tra xem ảnh chú thích, bản đồ khuyết tật trên tường, so sánh lịch sử và báo cáo do LLM tạo, sau đó rà soát, chỉnh sửa, phê duyệt và xuất báo cáo. Mỗi nội dung được sinh đều có dấu vết kiểm tra gồm ngữ cảnh truy xuất, lập luận, độ tin cậy và phiên bản mô hình/câu lệnh.
- Cung cấp bộ kiểm thử có thể đối chiếu bằng tính toán thủ công cho các công thức cốt lõi: độ tương đồng cosine, phân rã độ trễ, chỉ số đánh giá và chi phí; đồng thời xây dựng bộ đánh giá so sánh quy trình với các phương pháp đối chứng không truy xuất và dựa trên mẫu.

### c) Yêu cầu chức năng

#### Tiếp nhận dữ liệu drone – Người vận hành (Web; drone và phần mềm bay được mua, không tự phát triển)

- Tải lên từng ảnh hoặc một lô ảnh drone định dạng JPEG; tùy chọn hỗ trợ video và trích xuất khung hình. Gán dữ liệu cho công trình, tường/mặt ngoài và đợt kiểm tra. Kiểm tra loại tệp, kích thước, tệp hỏng và trùng lặp; hỗ trợ thử lại khi tải lên và kiểm tra tính toàn vẹn.
- Tự động trích xuất siêu dữ liệu chụp từ EXIF/XMP, gồm thời gian, GPS, độ cao, góc gimbal, mẫu camera và tiêu cự. Tùy chọn nhập nhật ký bay CSV/SRT do phần mềm của hãng xuất; cho phép nhập thủ công khi thiếu dữ liệu, chẳng hạn khoảng cách ước lượng đến tường.
- Cung cấp quy trình chụp và đánh dấu các lô ảnh không đáp ứng quy trình, như khoảng cách quá xa, độ chồng lấp thấp, ảnh mờ hoặc ánh sáng kém.

#### Backend và lưu trữ – Quản trị viên / Hệ thống

- Xác thực JWT và phân quyền theo vai trò: Người vận hành (Operator), Người kiểm tra (Inspector), Quản trị viên (Admin). Quản lý công trình, tường và đợt kiểm tra kèm trạng thái xử lý.
- Lưu ảnh trong kho đối tượng và siêu dữ liệu trong PostgreSQL. Sử dụng hàng đợi bất đồng bộ để mỗi lần tải lên tạo tác vụ phát hiện và lập báo cáo mà không chặn giao diện. Cung cấp REST API với tài liệu OpenAPI, nhật ký hệ thống và chức năng xuất CSV/JSON.
- Đặt ảnh lên mô hình tường 2D dạng ảnh ghép hoặc lưới tọa độ; liên kết cùng một khuyết tật qua nhiều đợt kiểm tra để theo dõi theo thời gian.

#### Phát hiện khuyết tật bằng AI – Hệ thống

- Phát hiện và định vị vết nứt, ẩm/thấm nước, bong tróc sơn; trả về loại, độ tin cậy và vị trí. Tiền xử lý ảnh bằng sàng lọc độ mờ và độ phơi sáng; hợp nhất các phát hiện trùng lặp từ ảnh chồng lấp.
- Ước tính kích thước khuyết tật, gồm chiều dài/chiều rộng vết nứt và diện tích vùng ẩm, từ thông số camera và khoảng cách lấy từ siêu dữ liệu, nhật ký bay hoặc thước chuẩn. Chuyển vị trí trên ảnh sang tọa độ tường. Lưu xác nhận/chỉnh sửa của người kiểm tra làm dữ liệu huấn luyện.

#### Lập báo cáo bằng RAG cục bộ – Hệ thống (mô-đun mang nội dung nghiên cứu)

- Kiểm tra hợp lệ từng bản ghi phát hiện trước khi tạo vector nhúng. Giá trị thiếu, không hữu hạn hoặc ngoài phạm vi phải được đánh dấu và không chuyển qua LLM. Xây dựng câu lệnh có cấu trúc từ bản ghi hiện tại và top-k = 5 hồ sơ đã xác minh/đoạn hướng dẫn được truy xuất bằng bge-m3, ChromaDB và độ tương đồng cosine.
- Chạy LLM lượng tử hóa cục bộ, với cấu hình cơ sở Qwen 2.5:3B Q4_K_M qua Ollama, để tạo mô tả khuyết tật, mức độ nghiêm trọng thấp/trung bình/cao, khuyến nghị theo dõi/xử lý và độ tin cậy do mô hình tự báo cáo. Đầu ra phải đúng cấu trúc đã định nghĩa, được kiểm tra theo lược đồ, bám sát dữ liệu đầu vào và không tự tạo khuyết tật hoặc số liệu.
- Kiểm soát mọi đầu ra: kết quả sai định dạng hoặc có độ tin cậy thấp hơn τ = 0,70, có thể cấu hình, phải chuyển sang hành động dự phòng thận trọng và được đánh dấu cần con người xem xét. Áp dụng độc lập các quy tắc xác định mức độ nghiêm trọng ngoài LLM. Chỉ thêm mới hoặc cập nhật vào kho tri thức các bản ghi đã được kiểm tra hợp lệ hoặc được người kiểm tra xác minh.
- Tạo báo cáo tổng hợp đợt kiểm tra bằng tiếng Việt và tiếng Anh, gồm tóm tắt, thống kê theo loại/diện tích và danh sách khuyết tật ưu tiên; hỗ trợ xuất PDF. Trả lời câu hỏi ngôn ngữ tự nhiên về lịch sử kiểm tra. Lưu dấu vết lập luận và các phiên bản báo cáo trước/sau chỉnh sửa.

#### Bảng điều khiển web – Người kiểm tra / Quản trị viên

- Duyệt công trình, tường và đợt kiểm tra; xem ảnh gốc và ảnh chú thích. Hiển thị bản đồ khuyết tật trên tường với vị trí, loại và mức độ nghiêm trọng. Lọc/tìm kiếm theo loại, mức độ, khu vực, thời gian và trạng thái xử lý.
- Rà soát, chỉnh sửa, phê duyệt và tải báo cáo; so sánh các đợt kiểm tra theo thời gian; xem biểu đồ tổng hợp. Cung cấp hộp trò chuyện để đặt câu hỏi bằng ngôn ngữ tự nhiên. Quản lý trạng thái và ghi chú khuyết tật: mới, đang theo dõi, đã sửa chữa. Hiển thị độ tin cậy và cờ “cần xem xét”.
- Quản trị viên quản lý người dùng và vai trò, danh mục khuyết tật, thang mức độ nghiêm trọng và các ngưỡng; cấu hình mô hình/câu lệnh/ngưỡng; quản lý nội dung kho tri thức, nhật ký hệ thống và nhật ký kiểm tra.

### d) Yêu cầu phi chức năng

- **Hiệu năng — mục tiêu ban đầu, sẽ chốt sau khi đo cấu hình cơ sở:** phát hiện ≤ 3 giây/ảnh trên GPU; sinh báo cáo cục bộ ≤ 10 giây/khuyết tật; tạo vector nhúng và truy xuất ≤ 0,5 giây/truy vấn. Tác vụ nặng chạy bất đồng bộ qua hàng đợi được cấu hình phù hợp với GPU phổ thông có VRAM ≥ 4 GB. Báo cáo độ trễ bằng giá trị trung bình và độ lệch chuẩn qua các lần chạy lặp lại.
- **Độ chính xác:** phát hiện đạt mAP@0.5 ≥ 0,6 hoặc F1 ≥ 0,7 cho từng lớp. Mức độ đồng thuận giữa kết quả phân mức nghiêm trọng và nhãn chuyên gia được đo bằng độ chính xác và F1 có trọng số. Đo tỷ lệ sinh thông tin không có căn cứ và giữ dưới mục tiêu được thống nhất, ví dụ < 5%. Độ tin cậy do mô hình tự báo cáo chỉ được dùng làm tín hiệu giám sát, không được xem là xác suất đã hiệu chuẩn.
- **Độ tin cậy vận hành:** đầu ra AI lỗi hoặc sai định dạng không bao giờ được lưu dưới dạng kết quả đã chấp nhận. Tác vụ được thử lại và lỗi được hiển thị. LLM cục bộ và kho vector tiếp tục hoạt động khi không có Internet. Có sao lưu cơ sở dữ liệu, kho đối tượng và kho vector.
- **Bảo mật và quyền riêng tư:** JWT kết hợp phân quyền theo vai trò (RBAC), mật khẩu được băm, HTTPS và kiểm tra tệp tải lên. Mặc định suy luận cục bộ để dữ liệu kiểm tra được giữ tại đơn vị. API LLM bên ngoài, chỉ dùng làm đối chứng tùy chọn, không nhận dữ liệu nhạy cảm. Người, biển số xe và khu vực riêng tư trong ảnh được làm mờ hoặc xử lý theo chính sách dữ liệu.
- **Khả năng sử dụng:** sau hướng dẫn ngắn, người vận hành có thể tải lên và gán một lô ≤ 200 ảnh trong ≤ 5 phút. Bảng điều khiển dễ hiểu với kỹ sư không có nền tảng AI; đánh dấu rõ nội dung do AI tạo, kết quả có độ tin cậy thấp và kết quả dự phòng.
- **Khả năng bảo trì:** kiến trúc mô-đun gồm tiếp nhận dữ liệu, backend, phát hiện, báo cáo RAG và bảng điều khiển. Có thể thay mô hình phát hiện và LLM qua cấu hình. Có tài liệu API, README, kiểm thử, tích hợp liên tục (CI) và hướng dẫn triển khai docker-compose cho máy suy luận cục bộ.
- **Khả năng tương thích:** bảng điều khiển chạy trên các phiên bản Chrome, Firefox và Edge gần đây; hỗ trợ định dạng ảnh/nhật ký của drone được chọn, gồm JPEG với EXIF/XMP và CSV/SRT. Máy suy luận cục bộ có GPU NVIDIA với VRAM ≥ 4 GB, chạy Ollama trên Windows 11 hoặc Linux; hỗ trợ triển khai bằng Docker.
- **Phần cứng và chi phí:** mua drone trong ngân sách nhóm đã thống nhất, kèm tài liệu so sánh mẫu thiết bị. Độ phân giải ảnh phải đủ quan sát vết nứt có chiều rộng mục tiêu ở khoảng cách chụp dự kiến; điều này cần được kiểm chứng trên drone đã mua. Báo cáo chi phí API trực tiếp tách biệt với chi phí điện và phần cứng.
- **Pháp lý và đạo đức:** chuyến bay tuân thủ quy định hiện hành, có sự cho phép của chủ sở hữu và theo quy trình an toàn của hãng. Bộ dữ liệu và ảnh có nguồn gốc, giấy phép rõ ràng. Báo cáo LLM được ghi nhãn là nội dung hỗ trợ; kết luận cuối cùng thuộc về kỹ sư kiểm tra.
- **Khả năng tái lập:** ghi lại hạt giống ngẫu nhiên cố định, phiên bản mô hình, câu lệnh và cấu hình. Chia dữ liệu theo đợt kiểm tra/công trình để tránh rò rỉ: các đợt trước bổ sung kho tri thức, các đợt sau được giữ riêng để đánh giá. Các phương pháp đối chứng sử dụng cùng đầu vào. Lưu đầu vào, đầu ra và điểm đánh giá phục vụ bài báo.

### e) Cơ sở lý thuyết và thực hành

Sinh viên áp dụng phát triển lặp theo Agile và mô hình hóa bằng UML 2.0. Tài liệu gồm: Yêu cầu người dùng; Đặc tả yêu cầu phần mềm (SRS); Kiến trúc hệ thống gồm tiếp nhận dữ liệu, backend/lưu trữ, phát hiện bằng AI, quy trình RAG cục bộ và bảng điều khiển; Lược đồ cơ sở dữ liệu; Tài liệu API; Thiết kế AI/RAG gồm câu lệnh, truy xuất và kiểm soát đầu ra; Quy trình chụp; Chiến lược và kết quả kiểm thử, bao gồm bộ kiểm thử có thể đối chiếu thủ công; Hướng dẫn triển khai; Hướng dẫn sử dụng; mã nguồn và bản demo có thể triển khai.

#### Backend và lưu trữ (phía máy chủ)

- Python FastAPI; PostgreSQL; lưu trữ đối tượng tương thích S3, ví dụ MinIO; hàng đợi tác vụ dựa trên Redis, ví dụ Celery/RQ; bộ phân tích EXIF/XMP và nhật ký bay; Docker/docker-compose; CI bằng GitHub Actions.

#### AI và suy luận cục bộ

- PyTorch với mô hình phát hiện/phân đoạn thuộc họ YOLO; bộ dữ liệu công khai như SDNET2018 và CODEBRIM để tiền huấn luyện, kết hợp ảnh drone thu thập để tinh chỉnh; Qwen 2.5:3B chạy qua Ollama với lượng tử hóa Q4_K_M và chuyển tải tính toán sang GPU bằng CUDA; kho vector ChromaDB; vector nhúng bge-m3; kiểm tra hợp lệ và quy tắc xác định mức độ nghiêm trọng được thực hiện độc lập ngoài LLM.

#### Phía máy khách (web)

- ReactJS + Vite, Tailwind + shadcn/ui, React Query; Recharts/Chart.js để thống kê; SVG/Canvas để xây dựng bản đồ tường và trình xem ảnh có chú thích.

#### Thu thập dữ liệu (mua thiết bị, không tự phát triển)

- Một drone thương mại có camera/gimbal, được vận hành bằng phần mềm bay của hãng. Người vận hành xuất ảnh và nhật ký bay nếu có, sau đó tải lên SkyInspect.

### f) Sản phẩm dự kiến bàn giao

- **Dịch vụ backend API và lưu trữ:** tiếp nhận dữ liệu, trích xuất siêu dữ liệu, quản lý công trình/tường/đợt kiểm tra, hàng đợi tác vụ và REST API với tài liệu OpenAPI.
- **Dịch vụ AI phát hiện:** mô hình phát hiện khuyết tật đã được huấn luyện và đánh giá, kèm dịch vụ suy luận và ánh xạ vị trí trên tường.
- **Quy trình lập báo cáo RAG cục bộ:** Ollama (Qwen 2.5:3B) + ChromaDB + bge-m3, sử dụng câu lệnh có cấu trúc, cơ chế dự phòng theo ngưỡng độ tin cậy, kiểm tra hợp lệ và dấu vết kiểm tra; kèm bộ kiểm thử có thể đối chiếu thủ công.
- **Bảng điều khiển web:** tải lên dữ liệu, xem ảnh chú thích, bản đồ khuyết tật trên tường, so sánh lịch sử, rà soát/phê duyệt/xuất báo cáo, truy vấn bằng ngôn ngữ tự nhiên và giao diện quản trị.
- Quy trình chụp, hướng dẫn triển khai, bộ dữ liệu đánh giá kèm kết quả thực nghiệm và bộ tài liệu kỹ thuật đầy đủ.

### g) Các gói công việc đề xuất

- **Gói 1 (Tuần 1–2): Nền tảng** – Xây dựng SRS và kiến trúc; lựa chọn và mua drone cùng giảng viên hướng dẫn; xây dựng quy trình chụp và thực hiện các chuyến bay lấy mẫu đầu tiên bằng phần mềm của hãng; khởi tạo backend, lược đồ PostgreSQL, xác thực JWT, lưu trữ đối tượng, Docker và CI/CD.
- **Gói 2 (Tuần 3–4): Tiếp nhận và lưu trữ dữ liệu** – Xây dựng API tải lên, trích xuất siêu dữ liệu EXIF/XMP và nhật ký bay, quản lý công trình/tường/đợt kiểm tra, hàng đợi tác vụ; xây dựng khung bảng điều khiển gồm đăng nhập, tải lên và danh sách đợt kiểm tra.
- **Gói 3 (Tuần 5–7): Phát hiện bằng AI** – Thu thập và gán nhãn dữ liệu, huấn luyện và đánh giá mô hình phát hiện, tiền xử lý, ước tính kích thước, ánh xạ vị trí trên tường; xây dựng trình xem ảnh chú thích trong bảng điều khiển.
- **Gói 4 (Tuần 8–9): Quy trình RAG cục bộ** – Xây dựng kho tri thức bằng ChromaDB + bge-m3, triển khai Ollama Qwen 2.5:3B, câu lệnh có cấu trúc, kiểm tra đầu vào, cơ chế dự phòng theo ngưỡng độ tin cậy và quy tắc xác định mức độ nghiêm trọng; tạo mô tả và mức độ nghiêm trọng cho từng khuyết tật.
- **Gói 5 (Tuần 10–11): Báo cáo và bảng điều khiển** – Xây dựng báo cáo tổng hợp tiếng Việt/tiếng Anh, bản đồ khuyết tật trên tường, bộ lọc, quy trình rà soát/phê duyệt, xuất PDF, truy vấn ngôn ngữ tự nhiên, giao diện xem dấu vết kiểm tra và giao diện quản trị.
- **Gói 6 (Tuần 12–13): Thực nghiệm** – Chuyên gia gán nhãn mức độ nghiêm trọng; so sánh với phương pháp không truy xuất, phương pháp dựa trên mẫu và phương pháp dùng LLM đám mây tùy chọn; đo độ trễ/chi phí; thực nghiệm loại bỏ hoặc thay đổi thành phần để đánh giá ảnh hưởng của k và τ; thực hiện bộ kiểm thử có thể đối chiếu thủ công.
- **Gói 7 (Tuần 14–15):** Kiểm tra thí điểm trên tường thực tế, kiểm thử khả năng sử dụng với người vận hành/người kiểm tra, hoàn thiện tài liệu, xây dựng bản demo và chuẩn bị bảo vệ.

## 4. Ý kiến khác (đề xuất các nội dung liên quan nếu có)

