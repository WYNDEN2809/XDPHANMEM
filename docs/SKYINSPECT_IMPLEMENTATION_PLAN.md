# SkyInspect – Kế hoạch triển khai đồ án

> **Jira Backlog:** [SKYIN – Jira Board](https://wydennguyen289.atlassian.net/jira/software/projects/SKYIN/boards/3/backlog)  
> **Tên đề tài:** SkyInspect – Hệ thống phát hiện và báo cáo khuyết tật tường công trình từ ảnh với AI Detection và Local RAG.

---

## 1. Mục tiêu dự án

Xây dựng một hệ thống hỗ trợ kiểm tra khuyết tật bề mặt tường công trình. Người dùng tải ảnh lên hệ thống; AI phát hiện và khoanh vùng khuyết tật; hệ thống truy xuất hồ sơ kiểm tra đã xác minh và tài liệu hướng dẫn liên quan để hỗ trợ tạo báo cáo. Inspector có quyền xem xét, chỉnh sửa và phê duyệt kết quả trước khi xuất báo cáo.

Các nhóm khuyết tật mục tiêu:

- **Crack:** vết nứt.
- **Damp / Seepage:** ẩm, thấm nước.
- **Paint Peeling:** bong tróc sơn.

Hệ thống là công cụ hỗ trợ ra quyết định, không thay thế kết luận của kỹ sư kiểm định.

## 2. Phạm vi và giả định triển khai

### 2.1. Phương án không mua drone

Để giảm chi phí, phiên bản triển khai có thể sử dụng:

1. Dataset ảnh công trình/khuyết tật có nguồn gốc và giấy phép sử dụng rõ ràng.
2. Ảnh tường do nhóm tự chụp bằng điện thoại để bổ sung dữ liệu thử nghiệm.
3. Ảnh drone có sẵn hoặc dữ liệu mượn từ trường/đơn vị khác, nếu tiếp cận được.

Không phát triển drone, mạch điện, firmware điều khiển bay hoặc ứng dụng điều khiển drone. Chỉ xử lý dữ liệu ảnh sau khi thu thập.

**Lưu ý cần thống nhất với giảng viên hướng dẫn:** đề cương ban đầu mô tả việc mua drone và thử nghiệm bằng ảnh drone thực tế. Nếu nhóm không mua/mượn drone, cần điều chỉnh cách diễn đạt tên đề tài, mục tiêu, quy trình thu thập dữ liệu và tiêu chí nghiệm thu cho phù hợp. Không nên tuyên bố hệ thống đã kiểm chứng trên dữ liệu drone nếu thực tế chỉ dùng ảnh điện thoại/dataset.

### 2.2. Giới hạn dữ liệu và đo đạc

- Hệ thống trích xuất EXIF/XMP khi ảnh có metadata.
- Trường metadata thiếu phải được đánh dấu là chưa có; cho phép nhập thủ công khi phù hợp.
- Nếu không có khoảng cách camera, thông số camera hoặc vật chuẩn kích thước, không được khẳng định kích thước thực tế của vết nứt.
- Khi thiếu GPS/flight log, hiển thị vị trí tương đối trên ảnh hoặc sơ đồ tường; không tự tạo tọa độ địa lý.

## 3. Công nghệ dự kiến

| Thành phần      | Công nghệ                              | Trách nhiệm                                                     |
| --------------- | -------------------------------------- | --------------------------------------------------------------- |
| Web frontend    | ReactJS, Vite, Tailwind CSS, shadcn/ui | Giao diện Operator, Inspector, Admin                            |
| Backend API     | Python, FastAPI, Pydantic              | REST API, xác thực, nghiệp vụ và điều phối xử lý                |
| Cơ sở dữ liệu   | PostgreSQL                             | Người dùng, công trình, tường, lần kiểm tra, phát hiện, báo cáo |
| Lưu trữ ảnh     | MinIO hoặc S3-compatible storage       | Ảnh gốc, ảnh đã chú thích, tệp báo cáo                          |
| Job queue       | Redis + Celery hoặc RQ                 | Xử lý ảnh/AI bất đồng bộ                                        |
| AI Detection    | PyTorch, YOLO-family                   | Phát hiện và định vị khuyết tật                                 |
| Embedding       | bge-m3                                 | Biểu diễn hồ sơ và tài liệu thành vector                        |
| Vector database | ChromaDB                               | Lưu và truy xuất dữ liệu tương tự                               |
| Local LLM       | Ollama + Qwen 2.5:3B (quantized)       | Hỗ trợ diễn giải và tạo báo cáo có cấu trúc                     |
| Triển khai      | Docker Compose, GitHub Actions         | Môi trường chạy, kiểm thử và CI                                 |

Các phiên bản thư viện/model cần được chốt và ghi lại trong cấu hình dự án để bảo đảm tái lập kết quả.

## 4. Kiến trúc và luồng xử lý

```mermaid
flowchart TD
    A[Operator tải ảnh lên] --> B[FastAPI kiểm tra file và metadata]
    B --> C[MinIO lưu ảnh gốc]
    B --> D[PostgreSQL lưu metadata]
    B --> E[Redis Queue tạo processing job]
    E --> F[AI Detection - YOLO]
    F --> G[Validate và lưu Detection]
    G --> H[Severity Rules xác định mức độ sơ bộ]
    G --> I[bge-m3 tạo embedding]
    I --> J[ChromaDB truy xuất hồ sơ/tài liệu liên quan]
    J --> K[Ollama - Qwen tạo nội dung báo cáo]
    K --> L[Schema validation và confidence gate]
    L --> M{Kết quả hợp lệ và đủ tin cậy?}
    M -- Không --> N[Fallback và yêu cầu Inspector xem xét]
    M -- Có --> O[Đưa vào hàng đợi Inspector review]
    N --> P[Inspector xem, sửa và phê duyệt]
    O --> P
    P --> Q[Audit trail và Report]
    Q --> R[React Dashboard / PDF Export]
```

### Nguyên tắc an toàn cho AI/RAG

- Không cho LLM tự tạo loại lỗi, số đo hoặc tọa độ không có trong dữ liệu đầu vào/ngữ cảnh truy xuất.
- Kiểm tra dữ liệu phát hiện trước khi embedding và trước khi gọi LLM.
- Dùng quy tắc xác định mức độ (deterministic severity rules) độc lập với LLM.
- Nếu output sai schema hoặc confidence dưới ngưỡng cấu hình, chuyển sang fallback và yêu cầu con người xem xét.
- Chỉ đưa hồ sơ đã được xác minh/phê duyệt vào knowledge base.
- Lưu model version, prompt version, retrieved context, kết quả và lịch sử chỉnh sửa để audit.

## 5. Vai trò người dùng

| Vai trò   | Quyền/chức năng chính                                                                |
| --------- | ------------------------------------------------------------------------------------ |
| Operator  | Đăng nhập, tải ảnh, gán ảnh vào công trình/tường/lần kiểm tra, xem trạng thái xử lý  |
| Inspector | Xem ảnh và kết quả AI, xác nhận/chỉnh sửa phát hiện, duyệt báo cáo, theo dõi lịch sử |
| Admin     | Quản lý người dùng/role, danh mục lỗi, cấu hình ngưỡng, knowledge base và audit log  |

## 6. Các Epic và công việc đề xuất trên Jira

> Các mục dưới đây là đề xuất phân rã công việc từ đề cương. Chúng **không phải** Jira issue đã tồn tại và chưa gán issue key, người thực hiện hoặc story point. Hãy tạo/cập nhật issue tương ứng trên [Jira Backlog SKYIN](https://wydennguyen289.atlassian.net/jira/software/projects/SKYIN/boards/3/backlog) và thay checklist này bằng issue key thực tế sau khi tạo.

### EPIC 1 – Phân tích yêu cầu và thiết kế hệ thống

- [ ] Chốt phạm vi phiên bản không mua drone và xin xác nhận của giảng viên.
- [ ] Viết User Requirements và SRS.
- [ ] Xác định Actor, Use Case và quyền Operator/Inspector/Admin.
- [ ] Vẽ Use Case Diagram, Class Diagram, Sequence Diagram và Activity Diagram.
- [ ] Thiết kế kiến trúc tổng thể và luồng dữ liệu.
- [ ] Thiết kế Database Schema và API contract.
- [ ] Xác định nguồn dataset, giấy phép, quy tắc gán nhãn và cách chia train/validation/test.

**Tiêu chí hoàn thành:** tài liệu được nhóm thống nhất; có sơ đồ UML, schema dữ liệu, danh sách API và phạm vi dữ liệu thử nghiệm.

### EPIC 2 – Backend nền tảng và quản lý dữ liệu

- [ ] Khởi tạo FastAPI project và cấu trúc module.
- [ ] Cấu hình PostgreSQL và migration.
- [ ] Xây dựng đăng nhập, JWT và role-based access control.
- [ ] Xây dựng CRUD Building.
- [ ] Xây dựng CRUD Wall/Facade.
- [ ] Xây dựng CRUD Inspection.
- [ ] Xây dựng quản lý User và Role cho Admin.
- [ ] Viết API documentation bằng OpenAPI.

**Tiêu chí hoàn thành:** API được bảo vệ theo role; dữ liệu công trình, tường và lần kiểm tra có thể tạo/đọc/cập nhật; có kiểm thử API cơ bản.

### EPIC 3 – Upload ảnh và quản lý lưu trữ

- [ ] Tạo API upload một ảnh và upload nhiều ảnh.
- [ ] Kiểm tra định dạng, dung lượng, file hỏng và file trùng.
- [ ] Lưu ảnh gốc vào MinIO/S3-compatible storage.
- [ ] Lưu metadata ảnh trong PostgreSQL.
- [ ] Trích xuất EXIF/XMP khi có.
- [ ] Cho phép nhập metadata còn thiếu bằng tay.
- [ ] Tạo Redis queue và job xử lý bất đồng bộ.
- [ ] Hiển thị trạng thái queued/processing/completed/failed.
- [ ] Kiểm tra retry và integrity sau upload.

**Tiêu chí hoàn thành:** Operator tải được ảnh; ảnh và metadata được lưu đúng; lỗi upload được thông báo; xử lý nền không làm treo request giao diện.

### EPIC 4 – AI Detection

- [ ] Khảo sát dataset cho crack, damp/seepage và paint peeling.
- [ ] Kiểm tra giấy phép và nguồn gốc dataset.
- [ ] Chuẩn hóa/gán nhãn dữ liệu.
- [ ] Chia train/validation/test theo nguyên tắc tránh rò rỉ dữ liệu.
- [ ] Huấn luyện hoặc fine-tune mô hình YOLO phù hợp.
- [ ] Xây dựng inference service.
- [ ] Trả về defect type, confidence và bounding box/mask.
- [ ] Lọc ảnh mờ/thiếu sáng hoặc đánh dấu chất lượng ảnh thấp.
- [ ] Gộp kết quả trùng lặp trên các ảnh chồng lấp khi có dữ liệu phù hợp.
- [ ] Lưu kết quả phát hiện và phiên bản model.
- [ ] Đánh giá precision, recall, F1 và mAP theo từng lớp.

**Tiêu chí hoàn thành:** inference service nhận ảnh và trả về kết quả có cấu trúc; kết quả được lưu; có báo cáo đánh giá trên tập test độc lập.

### EPIC 5 – Local RAG Reporting Pipeline

- [ ] Cài đặt Ollama và model Qwen đã chốt.
- [ ] Cài đặt ChromaDB và bge-m3.
- [ ] Chuẩn hóa detection record thành tài liệu có cấu trúc.
- [ ] Thu thập guideline và hồ sơ kiểm tra đã được xác minh.
- [ ] Tạo embedding và lưu knowledge base.
- [ ] Triển khai truy xuất top-k tài liệu/hồ sơ liên quan.
- [ ] Thiết kế prompt có cấu trúc.
- [ ] Yêu cầu output theo schema: REASONING, SEVERITY, RECOMMENDATION, CONFIDENCE.
- [ ] Validate input/output và kiểm tra giá trị thiếu/ngoài phạm vi.
- [ ] Triển khai confidence gate và fallback.
- [ ] Áp dụng severity rules độc lập với LLM.
- [ ] Chỉ lưu/upsert dữ liệu đã được xác minh.
- [ ] Lưu retrieved context, model version, prompt version và trace.
- [ ] Đo retrieval latency, generation latency và hallucination rate.

**Tiêu chí hoàn thành:** pipeline chạy local; kết quả đúng schema hoặc bị fallback; báo cáo có nguồn ngữ cảnh truy xuất; dữ liệu chưa xác minh không được tự động nhập vào knowledge base.

### EPIC 6 – React Web Dashboard

- [ ] Khởi tạo React + Vite và cấu hình giao diện.
- [ ] Xây dựng Login và phân quyền giao diện.
- [ ] Xây dựng Dashboard thống kê tổng quan.
- [ ] Xây dựng danh sách công trình, tường và lần kiểm tra.
- [ ] Xây dựng màn hình upload ảnh và trạng thái xử lý.
- [ ] Xây dựng Image Viewer hiển thị bounding box/mask.
- [ ] Xây dựng trang chi tiết phát hiện và mức độ.
- [ ] Xây dựng màn hình Inspector review/edit/approve.
- [ ] Xây dựng bộ lọc theo loại lỗi, mức độ, thời gian và trạng thái.
- [ ] Xây dựng trang so sánh lịch sử kiểm tra.
- [ ] Xây dựng trang quản trị cấu hình và knowledge base.
- [ ] Tích hợp React Query với REST API.

**Tiêu chí hoàn thành:** các vai trò sử dụng được đúng chức năng; ảnh gốc/kết quả AI hiển thị chính xác; Inspector có thể sửa và duyệt kết quả.

### EPIC 7 – Báo cáo và Audit Trail

- [ ] Tạo báo cáo theo từng lần kiểm tra.
- [ ] Tổng hợp số lượng lỗi theo loại, mức độ và khu vực.
- [ ] Tạo khuyến nghị theo kết quả đã xác minh.
- [ ] Hỗ trợ nội dung tiếng Việt và tiếng Anh.
- [ ] Xuất báo cáo PDF.
- [ ] Lưu phiên bản báo cáo trước và sau chỉnh sửa.
- [ ] Lưu lịch sử thao tác và người phê duyệt.
- [ ] Đánh dấu nội dung AI-generated, fallback và needs-review.

**Tiêu chí hoàn thành:** báo cáo xuất được PDF; truy vết được ai tạo/sửa/duyệt; nội dung AI chưa duyệt được phân biệt rõ với kết luận đã phê duyệt.

### EPIC 8 – Kiểm thử, tích hợp và triển khai

- [ ] Viết unit test cho validation, severity rules và xử lý dữ liệu.
- [ ] Viết integration test cho upload → detection → RAG → review → report.
- [ ] Viết API tests cho xác thực và phân quyền.
- [ ] Kiểm thử trường hợp ảnh lỗi, metadata thiếu, AI timeout và output sai schema.
- [ ] Đo latency từng công đoạn và tổng thời gian xử lý.
- [ ] Đánh giá AI theo từng lớp và đánh giá severity agreement.
- [ ] So sánh RAG với baseline không retrieval và template-based.
- [ ] Đóng gói Docker Compose.
- [ ] Cấu hình backup cho database, object storage và vector store.
- [ ] Viết README, Deployment Guide và User Manual.
- [ ] Chuẩn bị demo và tài liệu bảo vệ.

**Tiêu chí hoàn thành:** có thể dựng hệ thống theo hướng dẫn; luồng chính chạy end-to-end; có kết quả kiểm thử/benchmark và tài liệu bàn giao.

## 7. Gợi ý thứ tự thực hiện

| Thứ tự | Công việc                                          | Phụ thuộc                             |
| -----: | -------------------------------------------------- | ------------------------------------- |
|      1 | Phân tích yêu cầu, UML, database và API contract   | Không                                 |
|      2 | Backend nền tảng, PostgreSQL, authentication       | Bước 1                                |
|      3 | Upload ảnh, MinIO, metadata và job queue           | Bước 2                                |
|      4 | Dataset, gán nhãn và AI Detection                  | Bước 1; có thể làm song song bước 2–3 |
|      5 | RAG và kiểm soát đầu ra LLM                        | Bước 4 và nguồn tri thức đã xác minh  |
|      6 | React Dashboard và tích hợp API                    | API từ bước 2–5                       |
|      7 | Review, báo cáo PDF và audit trail                 | Bước 5–6                              |
|      8 | Kiểm thử end-to-end, benchmark, triển khai và demo | Các bước trên                         |

## 8. Definition of Done – Điều kiện hoàn thành một Jira task

Một task chỉ nên chuyển sang Done khi:

- [ ] Code đã được review.
- [ ] Đáp ứng acceptance criteria đã ghi trong Jira.
- [ ] Có kiểm thử phù hợp và kiểm thử đã chạy đạt.
- [ ] Không commit secret, token hoặc dữ liệu riêng tư.
- [ ] Có cập nhật API/schema/tài liệu nếu task làm thay đổi chúng.
- [ ] Đã tích hợp vào nhánh làm việc chung và có hướng dẫn kiểm tra/demo.

## 9. Các rủi ro cần theo dõi

| Rủi ro                                             | Cách giảm thiểu                                                                                     |
| -------------------------------------------------- | --------------------------------------------------------------------------------------------------- |
| Dataset không đủ chất lượng hoặc thiếu một lớp lỗi | Khảo sát dataset sớm; ghi rõ giới hạn; bổ sung ảnh do nhóm tự chụp nếu được phép                    |
| Ảnh thiếu metadata                                 | Cho nhập thủ công; hiển thị rõ trường chưa biết; không bịa GPS/kích thước                           |
| Mô hình dự đoán sai                                | Đánh giá theo từng lớp; hiển thị confidence; yêu cầu Inspector xác nhận                             |
| LLM tạo thông tin không có căn cứ                  | Schema validation, retrieval grounding, confidence gate, deterministic rules và human review        |
| GPU/VRAM không đáp ứng                             | Benchmark sớm; dùng model/quantization phù hợp; xử lý hàng đợi tuần tự                              |
| Phạm vi quá lớn                                    | Ưu tiên MVP: upload → detection → review → báo cáo; bổ sung RAG nâng cao sau                        |
| Không có drone thực tế                             | Thống nhất điều chỉnh phạm vi với giảng viên; mô tả trung thực nguồn dữ liệu và giới hạn thử nghiệm |

## 10. MVP đề xuất

Để bảo đảm có sản phẩm chạy được, MVP nên hoàn thành các chức năng sau trước:

1. Đăng nhập và phân quyền cơ bản.
2. Tạo công trình, tường và lần kiểm tra.
3. Upload ảnh và lưu trữ.
4. Chạy YOLO trên ảnh và hiển thị vùng phát hiện.
5. Inspector xác nhận/chỉnh sửa kết quả.
6. Tạo báo cáo kiểm tra cơ bản và xuất PDF.

Sau khi MVP ổn định, triển khai RAG top-k, confidence gate, audit trace đầy đủ, so sánh lịch sử và benchmark nghiên cứu.

## 11. Tài liệu tham khảo nội bộ

- Jira Backlog: [https://wydennguyen289.atlassian.net/jira/software/projects/SKYIN/boards/3/backlog](https://wydennguyen289.atlassian.net/jira/software/projects/SKYIN/boards/3/backlog)
- Đề cương SkyInspect của nhóm: dùng làm căn cứ cho phạm vi chức năng, kiến trúc và deliverables; các thay đổi do không mua drone cần được giảng viên hướng dẫn chấp thuận.

---

**Trạng thái tài liệu:** Bản kế hoạch đề xuất ban đầu. Cần cập nhật issue key, assignee, priority, sprint và tiến độ thực tế sau khi đối chiếu Jira.
