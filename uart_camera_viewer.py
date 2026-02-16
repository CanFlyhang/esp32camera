import struct
from typing import Generator, Tuple

import cv2
import numpy as np
import serial

FRAME_HEADER = b"\xA5\x5A"
HEADER_SIZE = 10


def open_serial(port: str, baudrate: int = 921600) -> serial.Serial:
    """
    打开串口
    """
    return serial.Serial(port=port, baudrate=baudrate, timeout=1)


def frames_from_serial(
    ser: serial.Serial,
) -> Generator[Tuple[int, bytes], None, None]:
    """
    从串口流中解析出一帧一帧的JPEG数据
    """
    buffer = bytearray()
    empty_counter = 0

    while True:
        data = ser.read(4096)
        if not data:
            empty_counter += 1
            if empty_counter % 100 == 0:
                print("串口暂无数据，请确认 ESP32 是否在发送...")
            continue

        empty_counter = 0
        buffer.extend(data)

        while True:
            header_index = buffer.find(FRAME_HEADER)
            if header_index < 0:
                if len(buffer) > 1:
                    buffer = buffer[-1:]
                break

            if header_index > 0:
                buffer = buffer[header_index:]

            if len(buffer) < HEADER_SIZE:
                break

            length, frame_id = struct.unpack_from("<II", buffer, 2)

            total_size = HEADER_SIZE + length
            if len(buffer) < total_size:
                break

            frame_data = bytes(buffer[HEADER_SIZE:total_size])
            buffer = buffer[total_size:]

            yield frame_id, frame_data


def show_video(port: str, baudrate: int = 921600) -> None:
    """
    打开串口并实时接收从ESP32发送过来的视频帧（当前环境不支持窗口显示时，改为定期保存图片）
    """
    ser = open_serial(port, baudrate)
    print(f"Open serial port {port} at {baudrate} baud")

    frame_count = 0

    try:
        for frame_id, jpeg_bytes in frames_from_serial(ser):
            img_array = np.frombuffer(jpeg_bytes, dtype=np.uint8)
            frame = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
            if frame is None:
                continue

            # 当前环境cv2.imshow不可用，改为保存图片文件
            if frame_count == 0:
                cv2.imwrite("frame_0.jpg", frame)
                print("已保存第一帧为 frame_0.jpg，手动打开看看效果。")
            elif frame_count % 50 == 0:
                filename = f"frame_{frame_count}.jpg"
                cv2.imwrite(filename, frame)
                print(f"已保存第 {frame_count} 帧为 {filename}")

            frame_count += 1

    finally:
        ser.close()
        try:
            cv2.destroyAllWindows()
        except cv2.error:
            pass


if __name__ == "__main__":
    show_video("COM19", 921600)