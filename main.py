"""
Windows安裝轉檔軟體教學：https://help.flipbuilder.com/docs/how-to-apply-gpl-ghostscript-as-the-render-engine-for-your-book-for-win/
↑不過目前新版安裝過程會自動加環境變數
pip install PyPDF2
python main.py

已知issue
經過列印 線上壓縮的 反而會越壓越大:D...
"""
import os
import subprocess
import sys

def compress_pdf(input_file_path, output_file_path, power=3):
    """
    使用 ghostscript 壓縮 PDF 檔案。

    :param input_file_path: 輸入的 PDF 檔案路徑。
    :param output_file_path: 輸出的 PDF 檔案路徑。
    :param power: 壓縮等級 (0-5)。
                0: 預設 (類似 screen)
                1: prepress (高品質, 300 dpi)
                2: ebook (中等品質, 150 dpi)
                3: screen (低品質, 72 dpi)
                4: printer (高品質, 300 dpi)
                5: extreme (極致壓縮, 圖片品質極低, 約 50 dpi)
    """
    quality = {
        0: '/default',
        1: '/prepress',
        2: '/ebook',
        3: '/screen',
        4: '/printer'
    }

    # 檢查輸入檔案是否存在
    if not os.path.isfile(input_file_path):
        print(f"錯誤: 找不到輸入檔案 '{input_file_path}'")
        return

    # 檢查 ghostscript 是否安裝
    gs_executable = "gswin64c" if sys.platform == "win32" else "gs"
    try:
        subprocess.check_output([gs_executable, "-version"])
    except FileNotFoundError:
        print("錯誤: 找不到 ghostscript。請確認您已經安裝並將其加入到您的 PATH 環境變數中。")
        return

    try:
        initial_size = os.path.getsize(input_file_path)
        print(f"原始檔案大小: {initial_size / 1024 / 1024:.2f} MB")

        # 建立 ghostscript 指令
        gs_command = [
            gs_executable,
            '-sDEVICE=pdfwrite',
            '-dCompatibilityLevel=1.4',
            '-dNOPAUSE',
            '-dQUIET',
            '-dBATCH',
        ]

        # 根據 power 等級選擇壓縮設定
        if power in quality:
            gs_command.append('-dPDFSETTINGS=' + quality[power])
        elif power == 5:
            # 極致壓縮設定：手動降低所有圖片的解析度至極低水平
            gs_command.extend([
                '-dColorImageResolution=50',
                '-dGrayImageResolution=50',
                '-dMonoImageResolution=50',
                '-dDownsampleColorImages=true',
                '-dDownsampleGrayImages=true',
                '-dDownsampleMonoImages=true',
            ])
        else:
            print(f"錯誤: 無效的 power 等級 '{power}'。請使用 0-5 之間的值。")
            return
        
        # 加入輸出與輸入檔案路徑
        gs_command.extend(['-sOutputFile=' + output_file_path, input_file_path])
        
        # 使用 ghostscript 進行壓縮
        subprocess.call(gs_command)

        # 檢查輸出檔案是否成功建立
        if not os.path.isfile(output_file_path) or os.path.getsize(output_file_path) == 0:
            print("壓縮失敗，輸出檔案未建立或大小為 0。請檢查 Ghostscript 是否正常運作。")
            return

        final_size = os.path.getsize(output_file_path)
        print(f"壓縮後檔案大小: {final_size / 1024 / 1024:.2f} MB")
        
        # 防止原始檔案大小為 0 的情況
        if initial_size > 0:
            print(f"壓縮率: {(initial_size - final_size) / initial_size * 100:.2f}%")
        else:
            print("原始檔案大小為 0，無法計算壓縮率。")


    except Exception as e:
        print(f"壓縮過程中發生錯誤: {e}")


if __name__ == '__main__':
    # ---- 請修改這裡的檔案路徑 ----
    input_pdf = "paper.pdf"  # 將 "paper.pdf" 換成您要壓縮的 PDF 檔案名稱
    output_pdf = "output.pdf" # 這是壓縮後輸出的檔案名稱
    # -----------------------------

    # 您可以調整 power 的數值來改變壓縮品質
    # 0: 預設, 1: 高品質 (檔案較大), 2: 電子書品質, 3: 螢幕品質 (檔案較小), 4: 列印品質
    # 5: 極致壓縮 (目標是最小檔案體積，圖片品質會非常低)
    compress_pdf(input_pdf, output_pdf, power=5)