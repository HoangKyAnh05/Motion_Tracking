# MotionTrack PC

Ứng dụng Windows chọn một người trong video, theo dõi chuyển động và xuất video crop bám theo người đó.

## Cài đặt

1. Cài Python 3.10 trở lên và bật tùy chọn **Add Python to PATH**.
2. Mở PowerShell trong thư mục dự án, chạy:

   ```powershell
   python -m pip install -r requirements.txt
   ```

## Chạy

- Nhấp đúp `run.bat`, hoặc chạy `python motion_track_app.py`.
- Mở video, tua tới khung hình thấy rõ người cần bám.
- Kéo chuột khoanh quanh người đó trong preview.
- Chọn khung dọc 9:16, vuông 1:1 hoặc ngang 16:9; chỉnh Zoom, Mượt và thời lượng.
- Bấm **Xuất clip** rồi chọn nơi lưu MP4.

Thời lượng mặc định là 10 giây. App dùng OpenCV MIL để tracking, FFmpeg để mã hóa H.264 và ghép lại âm thanh nguồn nếu video có audio. Nếu đối tượng bị che khuất lâu hoặc người khác mặc đồ tương tự, hãy tua tới một khung hình rõ và chọn lại đối tượng.

## Shortcut Desktop

Có thể tạo shortcut Windows trỏ tới `pythonw.exe` với đối số `motion_track_app.py` và chọn `MotionTrack_PC.ico` làm icon. Trên máy này shortcut đã được tạo sẵn ở Desktop.
