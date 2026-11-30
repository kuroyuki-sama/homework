from modules.grade_calculator import GradeCalculator
from modules.data_manager import DataManager
from modules.gui import GradePlannerGUI

import tkinter as tk


def main():
    data_manager = DataManager()
    calculator = GradeCalculator()

    # 저장된 학기별 성적을 Semester 객체 목록으로 불러오기
    semester_list = data_manager.load_data()

    root = tk.Tk()

    app = GradePlannerGUI(
        root=root,
        semester_list=semester_list,
        calculator=calculator,
        data_manager=data_manager
    )

    root.mainloop()


if __name__ == "__main__":
    main()
