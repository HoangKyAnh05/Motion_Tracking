# MotionTrack PC

Ứng dụng Windows chọn một người trong video, theo dõi chuyển động và xuất video crop bám theo người đó.

## Cài đặt

1. Cài Python 3.10 trở lên và bật tùy chọn **Add Python to PATH**.
2. Mở PowerShell trong thư mục dự án, cài phần nền:

   ```powershell
   python -m pip install -r requirements.txt
   ```

3. Để bật AI tự phát hiện lại người sau khi hụt, cài thêm:

   ```powershell
   python -m pip install -r requirements-ai.txt
   ```

   Lần xuất đầu tiên sẽ tải model YOLO11n. Máy không có GPU CUDA sẽ chạy model bằng CPU; máy có driver và PyTorch CUDA tương thích sẽ tự dùng GPU.

## Chạy

- Nhấp đúp `run.bat`, hoặc chạy `python motion_track_app.py`.
- Mở video, tua tới khung hình thấy rõ người cần bám.
- Kéo chuột khoanh quanh người đó trong preview.
- Chọn khung dọc 9:16, vuông 1:1 hoặc ngang 16:9; chỉnh Zoom, Mượt và thời lượng.
- Bấm **Xuất clip** rồi chọn nơi lưu MP4.

Thời lượng mặc định là 10 giây. Khi cài `requirements-ai.txt`, app dùng YOLO11n + BoT-SORT để phát hiện lại người liên tục, giữ ID theo dõi và so màu áo/vị trí khi cần bắt lại; OpenCV tracker chạy dự phòng qua khung hình bị che hoặc nhòe. Nếu gói AI chưa cài, app tự dùng CSRT/KCF nếu có trong bản OpenCV, nếu không sẽ dùng MIL. FFmpeg mã hóa H.264 và ghép lại âm thanh nguồn nếu video có audio. Che khuất kéo dài hoặc hai người mặc rất giống nhau vẫn có thể gây nhầm.

## Shortcut Desktop

Có thể tạo shortcut Windows trỏ tới `pythonw.exe` với đối số `motion_track_app.py` và chọn `MotionTrack_PC.ico` làm icon. Trên máy này shortcut đã được tạo sẵn ở Desktop.
