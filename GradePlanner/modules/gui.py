import tkinter as tk
from tkinter import messagebox, ttk

from .subject import Subject
from .semester import Semester
from .grade_calculator import GradeCalculator
from .data_manager import DataManager

# 평점 기준은 GradeCalculator의 기준을 공통으로 사용
GRADE_POINTS = GradeCalculator.GRADE_POINTS


class GradePlannerGUI:
    def __init__(self, root=None, semester_list=None, calculator=None, data_manager=None):
        """main.py에서 전달한 학기 목록과 계산·저장 객체를 사용합니다."""
        self.owns_root = root is None
        self.root = root if root is not None else tk.Tk()

        # main.py에서 전달받은 객체를 GUI의 기준 데이터로 사용
        self.semester_list = semester_list if semester_list is not None else []
        self.calculator = calculator if calculator is not None else GradeCalculator()
        self.data_manager = data_manager if data_manager is not None else DataManager()

        # GUI에서 입력하는 학기 순서(1학년 1학기 ~ 4학년 2학기)에 맞춰 정렬
        self._sort_semesters()

        self.root.title("GradePlanner - 학점 관리 및 목표 성적 시뮬레이터")
        self.root.geometry("840x640")
        self.root.resizable(False, False)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TNotebook.Tab", font=("맑은 고딕", 10, "bold"), padding=[14, 8])
        style.configure("TButton", font=("맑은 고딕", 10))
        style.configure("TLabel", font=("맑은 고딕", 10))
        style.configure("Treeview.Heading", font=("맑은 고딕", 10, "bold"))
        style.configure("Treeview", font=("맑은 고딕", 10), rowheight=26)

        # 시뮬레이션 과목은 실제 성적 데이터와 분리해 임시로 관리
        self.sim_courses = []
        self.current_screen = "main"

        self._build_layout()
        self.show_main_screen()

    def _semester_sort_key(self, semester):
        """학기 이름 '1-1', '1-2' 등을 정렬하기 위한 기준"""
        try:
            year, term = semester.semester_name.split("-")
            return int(year), int(term)
        except (ValueError, AttributeError):
            return 9999, 9999

    def _sort_semesters(self):
        self.semester_list.sort(key=self._semester_sort_key)

    def _get_course_rows(self):
        """화면에 표시할 (Semester, Subject) 쌍을 학기 순서대로 반환"""
        return [
            (semester, subject)
            for semester in self.semester_list
            for subject in semester.subjects
        ]

    def _get_or_create_semester(self, semester_name):
        """이름이 같은 학기가 있으면 반환하고, 없으면 새로 생성"""
        for semester in self.semester_list:
            if semester.semester_name == semester_name:
                return semester

        semester = Semester(semester_name)
        self.semester_list.append(semester)
        self._sort_semesters()
        return semester

    def _build_layout(self):
        """상단 헤더/네비게이션과 메인 콘텐츠 영역을 구성합니다."""
        top_frame = tk.Frame(self.root, bg="#2c3e50", height=56)
        top_frame.pack(fill="x")
        top_frame.pack_propagate(False)

        tk.Label(
            top_frame,
            text="🎓 GradePlanner",
            font=("맑은 고딕", 14, "bold"),
            fg="white",
            bg="#2c3e50",
        ).pack(side="left", padx=20)

        # 화면 전환 버튼 (메인 / 성적 관리 / 목표·시뮬레이션)
        nav_frame = tk.Frame(top_frame, bg="#2c3e50")
        nav_frame.pack(side="left", padx=10)

        tk.Button(
            nav_frame,
            text="메인",
            font=("맑은 고딕", 9, "bold"),
            bg="#34495e",
            fg="white",
            relief="flat",
            padx=10,
            pady=4,
            command=self.show_main_screen,
        ).pack(side="left", padx=3)

        tk.Button(
            nav_frame,
            text="학점·성적 관리",
            font=("맑은 고딕", 9, "bold"),
            bg="#34495e",
            fg="white",
            relief="flat",
            padx=10,
            pady=4,
            command=self.show_grade_screen,
        ).pack(side="left", padx=3)

        tk.Button(
            nav_frame,
            text="목표 역산·시뮬레이션",
            font=("맑은 고딕", 9, "bold"),
            bg="#34495e",
            fg="white",
            relief="flat",
            padx=10,
            pady=4,
            command=self.show_target_screen,
        ).pack(side="left", padx=3)

        # 우측 JSON 저장/불러오기 버튼
        tk.Button(
            top_frame,
            text="💾 JSON 저장",
            font=("맑은 고딕", 9, "bold"),
            bg="#27ae60",
            fg="white",
            relief="flat",
            padx=10,
            pady=4,
            command=self.save_json,
        ).pack(side="right", padx=(4, 18), pady=12)

        tk.Button(
            top_frame,
            text="📂 JSON 불러오기",
            font=("맑은 고딕", 9, "bold"),
            bg="#2980b9",
            fg="white",
            relief="flat",
            padx=10,
            pady=4,
            command=self.load_json,
        ).pack(side="right", padx=4, pady=12)

        # 화면이 교체될 컨테이너 프레임
        self.content_frame = tk.Frame(self.root, bg="#f8f9fa")
        self.content_frame.pack(fill="both", expand=True, padx=15, pady=15)

    def _clear_content(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    # ==========================================================
    # 기존 뼈대 메서드 1: 메인 화면
    # ==========================================================
    def show_main_screen(self):
        self.current_screen = "main"
        self._clear_content()

        total_credits, gpa = self._get_current_stats()

        # 상단 요약 카드
        summary_box = tk.Frame(
            self.content_frame, bg="white", bd=1, relief="solid", padx=20, pady=20
        )
        summary_box.pack(fill="x", pady=(0, 15))

        tk.Label(
            summary_box,
            text="현재 누적 성적 요약",
            font=("맑은 고딕", 13, "bold"),
            bg="white",
            fg="#2c3e50",
        ).pack(anchor="w")

        self.lbl_main_stats = tk.Label(
            summary_box,
            text=f"총 이수 학점: {total_credits} 학점   |   현재 누적 평점: {gpa:.2f} / 4.50",
            font=("맑은 고딕", 12),
            bg="white",
            fg="#2980b9",
        )
        self.lbl_main_stats.pack(anchor="w", pady=(8, 0))

        # PPT 핵심 기능 바로가기 카드 3종
        cards_frame = tk.Frame(self.content_frame, bg="#f8f9fa")
        cards_frame.pack(fill="both", expand=True)

        cards = [
            (
                "1. 학점 및 성적 관리",
                "과목명과 이수 학점, 성적을 입력하고\n현재 누적 학점 및 평점을 계산합니다.",
                "성적 관리 화면으로 이동",
                self.show_grade_screen,
            ),
            (
                "2. 목표 성적 역산 & 조합 시뮬레이션",
                "목표 누적 평점 달성에 필요한 학기 평점을 역산하고,\n과목별 예상 성적 조합을 시뮬레이션합니다.",
                "목표·시뮬레이션 화면으로 이동",
                self.show_target_screen,
            ),
            (
                "3. 성적 저장 및 조회 (JSON)",
                "학기별 성적 데이터를 JSON 파일로 저장하고\n이전 데이터를 불러와 조회합니다.",
                "JSON 파일 불러오기",
                self.load_json,
            ),
        ]

        for title, desc, btn_text, cmd in cards:
            card = tk.Frame(
                cards_frame, bg="white", bd=1, relief="solid", padx=18, pady=14
            )
            card.pack(fill="x", pady=7)

            left = tk.Frame(card, bg="white")
            left.pack(side="left", fill="both", expand=True)

            tk.Label(
                left,
                text=title,
                font=("맑은 고딕", 11, "bold"),
                bg="white",
                fg="#2c3e50",
            ).pack(anchor="w")
            tk.Label(
                left,
                text=desc,
                font=("맑은 고딕", 9),
                bg="white",
                fg="#555555",
                justify="left",
            ).pack(anchor="w", pady=(4, 0))

            tk.Button(
                card,
                text=btn_text,
                font=("맑은 고딕", 9, "bold"),
                bg="#3498db",
                fg="white",
                relief="flat",
                padx=12,
                pady=8,
                command=cmd,
            ).pack(side="right")

    # ==========================================================
    # 기존 뼈대 메서드 2: 학점 및 성적 관리 화면
    # ==========================================================
    def show_grade_screen(self):
        self.current_screen = "grade"
        self._clear_content()

        input_frame = ttk.LabelFrame(
            self.content_frame, text=" 과목 및 성적 입력 ", padding=12
        )
        input_frame.pack(fill="x", pady=(0, 10))

        ttk.Label(input_frame, text="학기:").grid(row=0, column=0, padx=4)
        self.cb_semester = ttk.Combobox(
            input_frame,
            values=["1-1", "1-2", "2-1", "2-2", "3-1", "3-2", "4-1", "4-2"],
            width=6,
            state="readonly",
        )
        self.cb_semester.current(0)
        self.cb_semester.grid(row=0, column=1, padx=4)

        ttk.Label(input_frame, text="과목명:").grid(row=0, column=2, padx=4)
        self.ent_subject = ttk.Entry(input_frame, width=22)
        self.ent_subject.grid(row=0, column=3, padx=4)

        ttk.Label(input_frame, text="학점:").grid(row=0, column=4, padx=4)
        self.cb_credit = ttk.Combobox(
            input_frame, values=[1, 2, 3, 4], width=4, state="readonly"
        )
        self.cb_credit.current(2)
        self.cb_credit.grid(row=0, column=5, padx=4)

        ttk.Label(input_frame, text="성적:").grid(row=0, column=6, padx=4)
        self.cb_grade = ttk.Combobox(
            input_frame,
            values=list(GRADE_POINTS.keys()),
            width=5,
            state="readonly",
        )
        self.cb_grade.current(0)
        self.cb_grade.grid(row=0, column=7, padx=4)

        ttk.Button(input_frame, text="추가", command=self._add_course).grid(
            row=0, column=8, padx=6
        )
        ttk.Button(input_frame, text="선택 삭제", command=self._delete_course).grid(
            row=0, column=9, padx=2
        )

        # 과목 목록 테이블
        tree_frame = ttk.Frame(self.content_frame)
        tree_frame.pack(fill="both", expand=True)

        cols = ("semester", "subject", "credit", "grade", "point")
        self.tree_grades = ttk.Treeview(
            tree_frame, columns=cols, show="headings", height=12
        )
        self.tree_grades.heading("semester", text="학기")
        self.tree_grades.heading("subject", text="과목명")
        self.tree_grades.heading("credit", text="이수 학점")
        self.tree_grades.heading("grade", text="성적")
        self.tree_grades.heading("point", text="평점")

        self.tree_grades.column("semester", width=80, anchor="center")
        self.tree_grades.column("subject", width=340, anchor="w")
        self.tree_grades.column("credit", width=100, anchor="center")
        self.tree_grades.column("grade", width=100, anchor="center")
        self.tree_grades.column("point", width=100, anchor="center")

        scrollbar = ttk.Scrollbar(
            tree_frame, orient="vertical", command=self.tree_grades.yview
        )
        self.tree_grades.configure(yscrollcommand=scrollbar.set)
        self.tree_grades.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # 하단 누적 학점·평점 표시
        bottom_box = tk.Frame(
            self.content_frame, bg="#ecf0f1", bd=1, relief="solid", padx=15, pady=10
        )
        bottom_box.pack(fill="x", pady=(10, 0))

        self.lbl_grade_summary = tk.Label(
            bottom_box,
            text="",
            font=("맑은 고딕", 11, "bold"),
            bg="#ecf0f1",
            fg="#2c3e50",
        )
        self.lbl_grade_summary.pack()

        self.refresh_display()

    # ==========================================================
    # 기존 뼈대 메서드 3: 목표 성적 역산 및 과목별 조합 시뮬레이션 화면
    # ==========================================================
    def show_target_screen(self):
        self.current_screen = "target"
        self._clear_content()

        # 상단: 목표 누적 학점 설정 & 필요 학기 학점 역산
        top_box = ttk.LabelFrame(
            self.content_frame, text=" 목표 누적 학점 설정 및 필요 학기 학점 역산 ", padding=12
        )
        top_box.pack(fill="x", pady=(0, 10))

        ttk.Label(top_box, text="목표 누적 평점:").grid(row=0, column=0, padx=5, pady=4)
        self.ent_target_gpa = ttk.Entry(top_box, width=10)
        self.ent_target_gpa.grid(row=0, column=1, padx=5, pady=4)

        ttk.Label(top_box, text="다음 학기 수강 예정 학점:").grid(
            row=0, column=2, padx=5, pady=4
        )
        self.ent_next_credits = ttk.Entry(top_box, width=10)
        self.ent_next_credits.grid(row=0, column=3, padx=5, pady=4)

        ttk.Button(
            top_box, text="필요 학기 학점 역산", command=self._calculate_required_gpa
        ).grid(row=0, column=4, padx=10, pady=4)

        self.lbl_target_result = tk.Label(
            top_box,
            text="목표 누적 평점과 다음 학기 수강 예정 학점을 입력하세요.",
            font=("맑은 고딕", 10, "bold"),
            fg="#2980b9",
        )
        self.lbl_target_result.grid(row=1, column=0, columnspan=5, sticky="w", padx=5, pady=(4, 0))

        # 하단: 과목별 성적 조합 시뮬레이션
        sim_box = ttk.LabelFrame(
            self.content_frame, text=" 과목별 성적 조합 시뮬레이션 ", padding=12
        )
        sim_box.pack(fill="both", expand=True)

        sim_input = ttk.Frame(sim_box)
        sim_input.pack(fill="x", pady=(0, 8))

        ttk.Label(sim_input, text="과목명:").pack(side="left", padx=3)
        self.ent_sim_sub = ttk.Entry(sim_input, width=22)
        self.ent_sim_sub.pack(side="left", padx=3)

        ttk.Label(sim_input, text="학점:").pack(side="left", padx=3)
        self.cb_sim_credit = ttk.Combobox(
            sim_input, values=[1, 2, 3, 4], width=4, state="readonly"
        )
        self.cb_sim_credit.current(2)
        self.cb_sim_credit.pack(side="left", padx=3)

        ttk.Label(sim_input, text="예상 성적:").pack(side="left", padx=3)
        self.cb_sim_grade = ttk.Combobox(
            sim_input,
            values=list(GRADE_POINTS.keys()),
            width=5,
            state="readonly",
        )
        self.cb_sim_grade.current(0)
        self.cb_sim_grade.pack(side="left", padx=3)

        ttk.Button(sim_input, text="추가", command=self._add_sim_course).pack(
            side="left", padx=6
        )
        ttk.Button(sim_input, text="삭제", command=self._delete_sim_course).pack(
            side="left", padx=2
        )

        # 선택 과목 성적 변경 라인
        edit_row = ttk.Frame(sim_box)
        edit_row.pack(fill="x", pady=(0, 6))
        ttk.Label(edit_row, text="선택 과목 예상 성적 변경:").pack(side="left")
        self.cb_edit_sim_grade = ttk.Combobox(
            edit_row,
            values=list(GRADE_POINTS.keys()),
            width=5,
            state="readonly",
        )
        self.cb_edit_sim_grade.current(1)
        self.cb_edit_sim_grade.pack(side="left", padx=6)
        ttk.Button(
            edit_row, text="적용", command=self._update_sim_grade
        ).pack(side="left")

        # 시뮬레이션 테이블
        cols = ("subject", "credit", "grade", "point")
        self.tree_sim = ttk.Treeview(sim_box, columns=cols, show="headings", height=7)
        self.tree_sim.heading("subject", text="예정 과목명")
        self.tree_sim.heading("credit", text="학점")
        self.tree_sim.heading("grade", text="예상 성적")
        self.tree_sim.heading("point", text="평점")

        self.tree_sim.column("subject", width=340, anchor="w")
        self.tree_sim.column("credit", width=100, anchor="center")
        self.tree_sim.column("grade", width=100, anchor="center")
        self.tree_sim.column("point", width=100, anchor="center")
        self.tree_sim.pack(fill="both", expand=True)

        # 달성 여부 및 응원/권유 메시지 출력 영역
        self.lbl_sim_status = tk.Label(
            sim_box,
            text="예상 과목을 추가하면 시뮬레이션 평점과 목표 달성 여부가 표시됩니다.",
            font=("맑은 고딕", 10, "bold"),
            fg="#2c3e50",
            justify="center",
        )
        self.lbl_sim_status.pack(pady=(8, 0))

        self.refresh_display()

    # ==========================================================
    # 기존 뼈대 메서드 4: 화면 갱신
    # ==========================================================
    def refresh_display(self):
        total_credits, gpa = self._get_current_stats()

        if self.current_screen == "main" and hasattr(self, "lbl_main_stats"):
            self.lbl_main_stats.config(
                text=f"총 이수 학점: {total_credits} 학점   |   현재 누적 평점: {gpa:.2f} / 4.50"
            )

        elif self.current_screen == "grade" and hasattr(self, "tree_grades"):
            for item in self.tree_grades.get_children():
                self.tree_grades.delete(item)
            for semester, subject in self._get_course_rows():
                self.tree_grades.insert(
                    "",
                    "end",
                    values=(
                        semester.semester_name,
                        subject.subject_name,
                        subject.credit,
                        subject.grade,
                        GRADE_POINTS[subject.grade],
                    ),
                )
            self.lbl_grade_summary.config(
                text=f"총 이수 학점: {total_credits} 학점   |   현재 누적 평균 평점: {gpa:.2f} / 4.50"
            )

        elif self.current_screen == "target" and hasattr(self, "tree_sim"):
            for item in self.tree_sim.get_children():
                self.tree_sim.delete(item)
            for c in self.sim_courses:
                self.tree_sim.insert(
                    "", "end", values=(c["subject"], c["credit"], c["grade"], c["point"])
                )
            self._refresh_sim_summary(total_credits, gpa)

    # ==========================================================
    # 내부 계산 및 이벤트 핸들러
    # ==========================================================
    def _get_current_stats(self):
        """재수강 과목은 가장 최근 학기의 정보만 반영한 누적 통계"""
        latest_subjects = {}

        for semester, subject in self._get_course_rows():
            key = subject.subject_name.strip().casefold()
            latest_subjects[key] = subject

        total_credits = sum(subject.credit for subject in latest_subjects.values())
        gpa = self.calculator.calculate_cumulative_gpa(self.semester_list)
        return total_credits, gpa

    def _add_course(self):
        subject_name = self.ent_subject.get().strip()
        if not subject_name:
            messagebox.showwarning("입력 오류", "과목명을 입력하세요.")
            return

        semester_name = self.cb_semester.get()
        semester = self._get_or_create_semester(semester_name)

        # 같은 학기 안에서 동일 과목명이 중복 등록되는 것 방지
        normalized_name = subject_name.casefold()
        for existing_subject in semester.subjects:
            if existing_subject.subject_name.strip().casefold() == normalized_name:
                messagebox.showwarning(
                    "중복 과목",
                    "같은 학기에 동일한 과목이 이미 등록되어 있습니다."
                )
                return

        grade = self.cb_grade.get()
        credit = int(self.cb_credit.get())
        new_subject = Subject(subject_name, credit, grade)
        semester.add_subject(new_subject)

        self.ent_subject.delete(0, tk.END)
        self.refresh_display()

    def _delete_course(self):
        selected = self.tree_grades.selection()
        if not selected:
            return

        idx = self.tree_grades.index(selected[0])
        course_rows = self._get_course_rows()
        if idx < len(course_rows):
            semester, subject = course_rows[idx]
            semester.delete_subject(subject.subject_name)

        self.refresh_display()

    def _calculate_required_gpa(self):
        try:
            target_gpa = float(self.ent_target_gpa.get())
            next_credits = int(self.ent_next_credits.get())
        except ValueError:
            messagebox.showerror("입력 오류", "목표 평점과 수강 예정 학점을 올바르게 입력하세요.")
            return

        if not (0.0 <= target_gpa <= 4.5) or next_credits <= 0:
            messagebox.showwarning("범위 오류", "목표 평점은 0.0~4.5, 수강 학점은 1 이상이어야 합니다.")
            return

        cur_credits, cur_gpa = self._get_current_stats()
        required_gpa = self.calculator.calculate_required_gpa(
            cur_gpa, cur_credits, target_gpa, next_credits
        )

        if required_gpa > 4.5:
            self.lbl_target_result.config(
                text=f"필요 학기 평점: {required_gpa:.2f} (4.5 초과) - 다음 학기 만점을 받아도 목표 달성이 어렵습니다. 목표나 수강 학점을 조정해 보세요!",
                fg="#e74c3c",
            )
        elif required_gpa <= 0:
            self.lbl_target_result.config(
                text="필요 학기 평점: 0.00 - 이미 목표 누적 평점을 달성했습니다. 여유롭게 준비하세요!",
                fg="#27ae60",
            )
        else:
            self.lbl_target_result.config(
                text=f"목표 {target_gpa:.2f} 달성을 위해 다음 학기({next_credits}학점) 필요 평균 평점은 {required_gpa:.2f} 입니다.",
                fg="#2980b9",
            )

    def _add_sim_course(self):
        subject = self.ent_sim_sub.get().strip()
        if not subject:
            messagebox.showwarning("입력 오류", "예정 과목명을 입력하세요.")
            return
        grade = self.cb_sim_grade.get()
        self.sim_courses.append(
            {
                "subject": subject,
                "credit": int(self.cb_sim_credit.get()),
                "grade": grade,
                "point": GRADE_POINTS[grade],
            }
        )
        self.ent_sim_sub.delete(0, tk.END)
        self.refresh_display()

    def _delete_sim_course(self):
        selected = self.tree_sim.selection()
        if not selected:
            return
        idx = self.tree_sim.index(selected[0])
        del self.sim_courses[idx]
        self.refresh_display()

    def _update_sim_grade(self):
        selected = self.tree_sim.selection()
        if not selected:
            return
        idx = self.tree_sim.index(selected[0])
        new_grade = self.cb_edit_sim_grade.get()
        self.sim_courses[idx]["grade"] = new_grade
        self.sim_courses[idx]["point"] = GRADE_POINTS[new_grade]
        self.refresh_display()

    def _refresh_sim_summary(self, cur_credits, cur_gpa):
        if not self.sim_courses:
            self.lbl_sim_status.config(
                text="예상 과목을 추가하면 시뮬레이션 평점과 목표 달성 여부가 표시됩니다.",
                fg="#2c3e50",
            )
            return

        sim_credits = sum(c["credit"] for c in self.sim_courses)
        sim_points = sum(c["credit"] * c["point"] for c in self.sim_courses)
        sim_gpa = sim_points / sim_credits
        final_gpa = ((cur_gpa * cur_credits) + sim_points) / (cur_credits + sim_credits)

        msg = f"예상 학기 평점: {sim_gpa:.2f}  |  예상 최종 누적 평점: {final_gpa:.2f}"
        color = "#2980b9"

        target_raw = self.ent_target_gpa.get().strip() if hasattr(self, "ent_target_gpa") else ""
        if target_raw:
            try:
                target_gpa = float(target_raw)
                if final_gpa >= target_gpa:
                    msg += f"\n🎉 목표 평점({target_gpa:.2f}) 달성 가능! 훌륭합니다!"
                    color = "#27ae60"
                else:
                    msg += f"\n🔥 목표 평점({target_gpa:.2f})까지 {target_gpa - final_gpa:.2f}점 부족합니다. 조금만 더 힘내세요!"
                    color = "#e67e22"
            except ValueError:
                pass

        self.lbl_sim_status.config(text=msg, fg=color)

    # ==========================================================
    # JSON 파일 저장 및 조회
    # ==========================================================
    def save_json(self):
        """DataManager를 통해 학기별 성적 데이터를 저장"""
        try:
            self.data_manager.save_data(self.semester_list)
            messagebox.showinfo("저장 완료", "성적 데이터가 grade_data.json에 저장되었습니다.")
        except Exception as e:
            messagebox.showerror("저장 오류", f"저장 실패:\n{e}")

    def load_json(self):
        """DataManager를 통해 저장된 학기별 성적 데이터를 불러오기"""
        try:
            self.semester_list = self.data_manager.load_data()
            self._sort_semesters()
            self.refresh_display()
            messagebox.showinfo("불러오기 완료", "저장된 성적 데이터를 불러왔습니다.")
        except Exception as e:
            messagebox.showerror("불러오기 오류", f"불러오기 실패:\n{e}")

    def run(self):
        if self.owns_root:
            self.root.mainloop()


if __name__ == "__main__":
    app = GradePlannerGUI()
    app.run()