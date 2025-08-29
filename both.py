import tkinter as tk
import difflib
from tkinter import filedialog

def load_file(side):
    filepath = filedialog.askopenfilename(filetypes=[("Python Files", "*.py"), ("All Files", "*.*")])
    if filepath:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        if side == "left":
            text_left.text.delete("1.0", "end")
            text_left.text.insert("1.0", content)
        else:
            text_right.text.delete("1.0", "end")
            text_right.text.insert("1.0", content)
            
def compare_code():
    left_lines = text_left.text.get("1.0", "end-1c").split("\n")
    right_lines = text_right.text.get("1.0", "end-1c").split("\n")

    sm = difflib.SequenceMatcher(None, left_lines, right_lines)
    opcodes = sm.get_opcodes()

    new_left, new_right = [], []

    # 텍스트 초기화
    text_left.text.delete("1.0", "end")
    text_right.text.delete("1.0", "end")

    # 태그 초기화
    for tag in ["insert", "delete", "replace"]:
        text_left.text.tag_remove(tag, "1.0", "end")
        text_right.text.tag_remove(tag, "1.0", "end")

    # opcode 해석 → 좌우 동기화된 리스트 생성
    for tag, i1, i2, j1, j2 in opcodes:
        if tag == "equal":
            for i, j in zip(range(i1, i2), range(j1, j2)):
                new_left.append(left_lines[i])
                new_right.append(right_lines[j])
        elif tag == "replace":
            for i, j in zip(range(i1, i2), range(j1, j2)):
                new_left.append(left_lines[i])
                new_right.append(right_lines[j])
            while len(new_left) < len(new_right):
                new_left.append("")
            while len(new_right) < len(new_left):
                new_right.append("")
        elif tag == "delete":  # 왼쪽만 있음
            for i in range(i1, i2):
                new_left.append(left_lines[i])
                new_right.append("")   # 오른쪽 빈줄
        elif tag == "insert":  # 오른쪽만 있음
            for j in range(j1, j2):
                new_left.append("")    # 왼쪽 빈줄
                new_right.append(right_lines[j])

    # 최종 텍스트 삽입
    for line in new_left:
        text_left.text.insert("end", line + "\n")
    for line in new_right:
        text_right.text.insert("end", line + "\n")

    # 라인넘버 갱신
    text_left.update_linenumbers_from_lines(new_left, new_right)
    text_right.update_linenumbers_from_lines(new_right, new_left)

    # 차이 강조
    for idx, (l, r) in enumerate(zip(new_left, new_right), start=1):
        if l != r:
            if l and not r:   # 왼쪽만 있음
                text_left.text.tag_add("delete", f"{idx}.0", f"{idx}.end+1c")
                text_right.text.tag_add("empty", f"{idx}.0", f"{idx}.end+1c")  # 오른쪽은 빈줄이므로 흰색
            elif r and not l: # 오른쪽만 있음
                text_right.text.tag_add("insert", f"{idx}.0", f"{idx}.end+1c")
                text_left.text.tag_add("empty", f"{idx}.0", f"{idx}.end+1c")   # 왼쪽 빈줄 흰색
            else:             # 양쪽 다름
                text_left.text.tag_add("replace", f"{idx}.0", f"{idx}.end+1c")
                text_right.text.tag_add("replace", f"{idx}.0", f"{idx}.end+1c")
    
    #     # 왼쪽만 있는 줄 → 빨강
    # text_left.text.tag_config("delete", background="#e34e43", foreground="black")
    # text_right.text.tag_config("delete", background="#e34e43", foreground="black")
    
    # # 오른쪽만 있는 줄 → 파랑
    # text_left.text.tag_config("insert", background="#3399ff", foreground="black")
    # text_right.text.tag_config("insert", background="#3399ff", foreground="black")
    
    # # 교체된 줄 → 주황
    # text_left.text.tag_config("replace", background="#ff9900", foreground="black")
    # text_right.text.tag_config("replace", background="#ff9900", foreground="black")


    
class CodeText(tk.Frame):
    def __init__(self, master, **kwargs):
        super().__init__(master)
        self.font_size = 12
        self.text = tk.Text(self, wrap="none", bg="#333333", fg="orange",
                            insertbackground="white", font=("Consolas", self.font_size),
                            undo=True,              # ✅ Undo/Redo 가능하게
                            autoseparators=True,    # ✅ 입력 단위 구분
                            maxundo=-1,             # ✅ 제한 없음
                            **kwargs)
        self.text.pack(side="right", fill="both", expand=True)

        self.linenumbers = tk.Text(self, width=5, padx=4, takefocus=0, border=0,
                                   background="#333333", foreground="orange",
                                   state="disabled", font=("Consolas", self.font_size))
        self.linenumbers.pack(side="left", fill="y")

                # 라인 넘버 영역은 클릭/드래그/스크롤 불가
        self.linenumbers.bind("<MouseWheel>", lambda e: "break")
        self.linenumbers.bind("<Button-1>", lambda e: "break")
        self.linenumbers.bind("<B1-Motion>", lambda e: "break")
        self.linenumbers.bind("<Key>", lambda e: "break")
        
    def update_linenumbers_from_lines(self, my_lines, other_lines):
        self.linenumbers.config(state="normal")
        self.linenumbers.delete("1.0", "end")
    
        display_num = 1
        for i, line in enumerate(my_lines):
            if line.strip() == "" and other_lines[i].strip() != "":
                # 상대편에만 있는 경우 → 번호 없음
                self.linenumbers.insert("end", "\n")
            else:
                self.linenumbers.insert("end", f"{display_num}\n")
                display_num += 1
    
        self.linenumbers.config(state="disabled")
        
    def update_linenumbers(self, max_lines=None):
        """줄 번호를 max_lines 기준으로 맞춤"""
        self.linenumbers.config(state="normal")
        self.linenumbers.delete("1.0", tk.END)

        line_count = int(self.text.index("end-1c").split(".")[0])
        limit = max_lines if max_lines else line_count

        for i in range(1, limit+1):
            if i <= line_count:
                self.linenumbers.insert(tk.END, f"{i}\n")
            else:
                self.linenumbers.insert(tk.END, "\n")
        self.linenumbers.config(state="disabled")

    def change_font_size(self, delta):
        """글자 크기 조절"""
        self.font_size += delta
        if self.font_size < 8:
            self.font_size = 8
        self.text.config(font=("Consolas", self.font_size))
        self.linenumbers.config(font=("Consolas", self.font_size))


def sync_scroll_y(*args):
    text_left.text.yview(*args)
    text_right.text.yview(*args)
    text_left.linenumbers.yview(*args)
    text_right.linenumbers.yview(*args)
    vscrollbar.set(*args)

def sync_scroll_x(*args):
    text_left.text.xview(*args)
    text_right.text.xview(*args)
    hscrollbar.set(*args)

def on_mousewheel(event):
    text_left.text.yview_scroll(int(-1*(event.delta/120)), "units")
    text_right.text.yview_scroll(int(-1*(event.delta/120)), "units")
    text_left.linenumbers.yview_scroll(int(-1*(event.delta/120)), "units")
    text_right.linenumbers.yview_scroll(int(-1*(event.delta/120)), "units")
    return "break"


root = tk.Tk()
root.title("좌/우 코드 비교기")




# 최상단 버튼 영역 (전체 컨테이너)
# 최상단 버튼 영역 (전체 컨테이너)
btn_frame = tk.Frame(root)
btn_frame.pack(side="top", fill="x")

# 둘째줄 (중앙 정렬)
btn_frame_bottom = tk.Frame(btn_frame)
btn_frame_bottom.pack(side="top", pady=3)

# 첫째줄 (grid 배치)
btn_frame_top = tk.Frame(btn_frame)
btn_frame_top.pack(side="top", fill="x")

btn_frame_top.columnconfigure(0, weight=1)  # 왼쪽 그룹
btn_frame_top.columnconfigure(1, weight=1)  # 중앙 비교
btn_frame_top.columnconfigure(2, weight=1)  # 오른쪽 그룹

# 왼쪽 그룹
left_group = tk.Frame(btn_frame_top)
left_group.grid(row=0, column=0, sticky="w")
tk.Button(left_group, text="왼쪽 되돌리기", command=lambda: text_left.text.edit_undo()).pack(side="left", padx=2)
tk.Button(left_group, text="왼쪽 다시실행", command=lambda: text_left.text.edit_redo()).pack(side="left", padx=2)
tk.Button(left_group, text="왼쪽 비우기", bg="red", fg="white",
          command=lambda: (text_left.text.delete("1.0", tk.END),
                           text_left.update_linenumbers_from_lines([], []))).pack(side="left", padx=2)


# 중앙 비교 버튼
btn_compare = tk.Button(
    btn_frame_top,
    text="비교",
    command=compare_code,
    font=("맑은 고딕", 12, "bold"),
    bg="#4CAF50", fg="white",
    activebackground="#45a049", activeforeground="white",
    padx=10, pady=1
)
btn_compare.grid(row=0, column=1)

# 오른쪽 그룹
right_group = tk.Frame(btn_frame_top)
right_group.grid(row=0, column=2, sticky="e")



tk.Button(right_group, text="오른쪽 비우기", bg="pink", fg="white",
          command=lambda: (text_right.text.delete("1.0", tk.END),
                           text_right.update_linenumbers_from_lines([], []))).pack(side="left", padx=2)
tk.Button(right_group, text="오른쪽 되돌리기", command=lambda: text_right.text.edit_undo()).pack(side="left", padx=2)
tk.Button(right_group, text="오른쪽 다시실행", command=lambda: text_right.text.edit_redo()).pack(side="left", padx=2)

# # 둘째줄 (중앙 정렬)
# btn_frame_bottom = tk.Frame(btn_frame)
# btn_frame_bottom.pack(side="top", pady=3)

tk.Button(btn_frame_bottom, text="왼쪽 불러오기", command=lambda: load_file("left")).pack(side="left", padx=2)

btn_font_plus = tk.Button(btn_frame_bottom, text="글자 크게",
                          command=lambda: (text_left.change_font_size(2), text_right.change_font_size(2)))
btn_font_plus.pack(side="left", padx=5)

btn_font_minus = tk.Button(btn_frame_bottom, text="글자 작게",
                           command=lambda: (text_left.change_font_size(-2), text_right.change_font_size(-2)))
btn_font_minus.pack(side="left", padx=5)

btn_clear_all = tk.Button(btn_frame_bottom, text="전체 비우기",
                          command=lambda: (text_left.text.delete("1.0", tk.END),
                                           text_right.text.delete("1.0", tk.END),
                                           text_left.update_linenumbers_from_lines([], []),
                                           text_right.update_linenumbers_from_lines([], [])))
btn_clear_all.pack(side="left", padx=5)

tk.Button(btn_frame_bottom, text="오른쪽 불러오기", command=lambda: load_file("right")).pack(side="left", padx=2)


# 중앙 정렬 효과
btn_frame_bottom.pack(anchor="center")




# 메인 프레임
frame = tk.Frame(root)
frame.pack(fill="both", expand=True)

# grid 설정
frame.columnconfigure(0, weight=1)
frame.columnconfigure(1, weight=1)
frame.columnconfigure(2, weight=0)   # 스크롤바 고정
frame.rowconfigure(0, weight=1)

# 좌/우 텍스트 박스
text_left = CodeText(frame)
text_left.grid(row=0, column=0, sticky="nsew")

text_right = CodeText(frame)
text_right.grid(row=0, column=1, sticky="nsew")

# 태그 스타일
text_left.text.tag_config("delete", background="#e34e43", foreground="black")
text_right.text.tag_config("insert", background="#3399ff", foreground="black")
text_left.text.tag_config("replace", background="#ff9900", foreground="black")
text_right.text.tag_config("replace", background="#ff9900", foreground="black")
text_left.text.tag_config("empty", background="#ffffff", foreground="black")
text_right.text.tag_config("empty", background="#ffffff", foreground="black")

# 세로 스크롤바 (grid)
vscrollbar = tk.Scrollbar(frame, orient="vertical", command=sync_scroll_y)
vscrollbar.grid(row=0, column=2, sticky="ns")

# 가로 스크롤바 (root 전체에 pack 가능)
hscrollbar = tk.Scrollbar(root, orient="horizontal", command=sync_scroll_x)
hscrollbar.pack(side="bottom", fill="x")

# 스크롤 동기화
text_left.text.config(yscrollcommand=vscrollbar.set, xscrollcommand=hscrollbar.set)
text_right.text.config(yscrollcommand=vscrollbar.set, xscrollcommand=hscrollbar.set)

# 마우스 휠 동기화
text_left.text.bind("<MouseWheel>", on_mousewheel)
text_right.text.bind("<MouseWheel>", on_mousewheel)
# text_left.text.bind("<KeyRelease>", lambda e: compare_code())
# text_right.text.bind("<KeyRelease>", lambda e: compare_code())

root.mainloop()
