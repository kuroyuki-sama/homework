# grade_calculator.py 강승균

class GradeCalculator:
    GRADE_POINTS = {
        "A+": 4.5,
        "A0": 4.0,
        "B+": 3.5,
        "B0": 3.0,
        "C+": 2.5,
        "C0": 2.0,
        "D+": 1.5,
        "D0": 1.0,
        "F": 0.0
    }

    # 학기별 평점 계산
    def calculate_semester_gpa(self, semester) -> float:
        total_credits = 0
        total_points = 0.0

        for subject in semester.subjects:
            credit = subject.credit
            grade = subject.grade

            if grade not in self.GRADE_POINTS:
                raise ValueError(f"잘못된 성적입니다: {grade}")

            total_credits += credit
            total_points += credit * self.GRADE_POINTS[grade]

        if total_credits == 0:
            return 0.0

        return total_points / total_credits

    # 누적 평점 계산
    def calculate_cumulative_gpa(self, semester_list) -> float:
        latest_subjects = {}

        for semester in semester_list:
            for subject in semester.subjects:
                subject_name = subject.subject_name.strip().casefold()
                latest_subjects[subject_name] = subject

        total_credits = 0
        total_points = 0.0

        for subject in latest_subjects.values():
            credit = subject.credit
            grade = subject.grade

            if grade not in self.GRADE_POINTS:
                raise ValueError(f"잘못된 성적입니다: {grade}")

            total_credits += credit
            total_points += credit * self.GRADE_POINTS[grade]

        if total_credits == 0:
            return 0.0

        return total_points / total_credits

    # 목표 누적 평점 달성에 필요한 다음 학기 평점 계산
    def calculate_required_gpa(
        self,
        current_gpa,
        current_credits,
        target_gpa,
        next_credits
    ) -> float:

        if not 0.0 <= target_gpa <= 4.5:
            raise ValueError("목표 평점은 0.0~4.5 사이여야 합니다.")

        if current_credits < 0:
            raise ValueError("현재 이수 학점은 음수일 수 없습니다.")

        if next_credits <= 0:
            raise ValueError("다음 학기 이수 학점은 0보다 커야 합니다.")

        total_credits = current_credits + next_credits

        required_gpa = (
            target_gpa * total_credits
            - current_gpa * current_credits
        ) / next_credits

        return required_gpa

#calculate_required_gpa 의 반환값이 4.5 초과면 달성불가, 0 이하면 달성완료

