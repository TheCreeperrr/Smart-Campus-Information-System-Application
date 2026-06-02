import hashlib
import shutil
import os
import config as cf
import time
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from tabulate import tabulate
import warnings
import re

warnings.filterwarnings('ignore')

# ----- Lab 6 ----- File Handling: Save and Upload Student Data, Using Both .txt And .csv Files.

#Load Student Data
student_data = dict()
with open('data/student_data.txt', 'r') as f:
    doc = f.readlines()
    for line in doc:
        ID, name, score = line.strip().split(',')
        student_data[int(ID)] = {'name': name, 'score': int(score)}

#Load Passwords
passwords = dict()
with open('data/passwords.txt', 'r') as f:
    doc = f.readlines()
    for line in doc:
        ID, password = line.strip().split(',')
        passwords[int(ID)] = password

#Load Courses
course_data = pd.read_csv('data/courses.csv')
course_data["student_id"] = course_data["student_id"].astype(int)

#Load Events
events_data = pd.read_csv('data/events.csv')
events_data["student_id"] = events_data["student_id"].astype(int)

#Load Fees
student_fees = pd.read_csv('data/fees.csv')
student_fees = student_fees.fillna(0).astype(int)

# ----- Utility Functions -----

def clear():
    print('\033[2J\033[3J\033[H', end='')


def enter_prompt(): 
    input('\033[90mPress Enter to continue...\033[0m')
    clear()


def title(t): 
    print(f"{cf.BLUE}{t}{cf.RESET}")


def seperator():
    print('-'*shutil.get_terminal_size().columns)


def login_password_input():
    password = input("Enter Password: ")
    hashed_password = hashlib.sha256(password.encode()).hexdigest()
    return hashed_password


# ----- LOGIN SYSTEM -----

def login():
    try:
        login_or_create_acc = int(input("1. Login to existing account\n2. Create new account\nEnter Choice: "))
        clear()

        #Login to existing account
        if login_or_create_acc==1:
            title("ACCOUNT LOGIN")
            seperator()
            student_id = int(input("Enter Student ID: "))
            if student_id not in student_data:
                print(f"{cf.RED}ID does not exist. Restart the program to create a new account.{cf.RESET}")
                return False
            for _ in range(3):
                password = login_password_input()
                if password==passwords[student_id]:
                    print(f"{cf.GREEN}Successful Login.{cf.RESET}")
                    return student_id
                else:
                    print(f"{cf.RED}Incorrect password.{cf.RESET}")
            else:
                print(f"{cf.RED}Too many incorrect attempts. Restart program to retry.{cf.RESET}")
                return False

        #Create new account
        elif login_or_create_acc==2:
            title("CREATE NEW ACCOUNT")
            seperator()
            student_id = int(input("Enter new Student ID: "))
            if student_id in student_data:
                print(f"{cf.ORANGE}ID {student_id} already exists. Restart program to login to account.{cf.RESET}")
                return False
            name = input("Enter Your Name: ")
            if ',' in name:
                print(f"{cf.RED}Name cannot include commas.{cf.RESET}")
                return False
            score = int(input("Enter Your Score: "))
            password = login_password_input()
            print("Confirm Password:")
            confirm = login_password_input()
            if confirm!=password:
                print(f"{cf.RED}Passwords do not match. Please restart the program and try again.{cf.RESET}")
                return False
            student_data[student_id] = {'name': name, 'score': score}
            with open('data/student_data.txt', 'a') as f:
                f.write(f'{student_id},{name},{score}\n')
            with open('data/passwords.txt', 'a') as f:
                f.write(f'{student_id},{password}\n')

            print(f'{cf.GREEN}Successfully created account.{cf.RESET}')
            return student_id

        else:
            raise ValueError

    except ValueError:
        print(f"{cf.RED}Invalid Input. Restart program to retry.{cf.RESET}")
        return False


# ----- Lab 1 ----- Student Registration and Grade Evaluation

def grade_and_remark(score):
    if score>100: return f'{cf.RED}Hmm...{cf.RESET}', f'{cf.RED}Cheater.{cf.RESET}'
    if score==100: return f'{cf.MAGENTA}SS{cf.RESET}', 'Perfect!'                                                                            ,                                   '\033[91mP\033[93me\033[92mr\033[96mf\033[94me\033[95mc\033[91mt\033[93m \033[92mS\033[96mc\033[94mo\033[95mr\033[91me\033[93m!\033[0m'
    if score>=90: return f'{cf.GOLD}S{cf.RESET}', f'{cf.GOLD}Excellent!{cf.RESET}'
    if score>=80: return f'{cf.GREEN}A+{cf.RESET}', f'{cf.GREEN}Great!{cf.RESET}'
    if score>=70: return f'{cf.GREEN}A{cf.RESET}', f'{cf.GREEN}Good{cf.RESET}'
    if score>=60: return f'{cf.ORANGE}B{cf.RESET}', f'{cf.ORANGE}Average{cf.RESET}'
    if score>=50: return f'{cf.ORANGE}C{cf.RESET}', f'{cf.ORANGE}Slight Improvement Needed{cf.RESET}'
    if score>=0: return f'{cf.RED}F{cf.RESET}', f'{cf.RED}Improvement Needed{cf.RESET}'
    return f'{cf.MAGENTA}X{cf.RESET}', f'{cf.MAGENTA}How did you score negative marks???{cf.RESET}'


def view_profile(ID):
    name, score = student_data[ID]['name'], student_data[ID]['score']
    grade, remarks = grade_and_remark(score)
    print(f"NAME     : {name}")
    print(f"SCORE    : {score}")
    print(f"GRADE    : {grade}")
    print(f"REMARKS  : {remarks}")
    enter_prompt()


# ----- Lab 2 ----- Course Enrollment Management

def course_enrollment(ID):
    global course_data
    print("1. View Enrolled Courses")
    print("2. Enroll New Course")
    print("3. Unenroll From Course")
    try:
        choice = int(input("Enter Choice: "))
        clear()
        match choice:
            case 1:
                title("ENROLLED COURSES")
                seperator()
                if ID not in course_data["student_id"].values:
                    print(f'{cf.RED}No enrolled courses found.{cf.RESET}')
                else:
                    print(tabulate(course_data[course_data["student_id"]==ID].drop(columns=["student_id"]), headers=['Course Name', 'Credits'], tablefmt='rounded_outline', showindex=False))

            case 2:
                title("ENROLL")
                seperator()
                course_name = input("Enter Course Name: ")
                if course_name in course_data[course_data['student_id']==ID]["course_name"].values:
                    print(f"{cf.ORANGE}You are already enrolled in this course.{cf.RESET}")
                else:
                    course_credits = int(input("Enter Course Credits: "))
                    new_data = {'student_id': ID, 'course_name': course_name, 'course_credits': course_credits}
                    course_data = pd.concat([course_data, pd.DataFrame([new_data])], ignore_index=True)
                    course_data.to_csv('data/courses.csv', index=False)
                    print(f"{cf.GREEN}You have been enrolled into {course_name.upper()}.{cf.RESET}")

            case 3:
                title("UNENROLL")
                seperator()
                course_name = input("Enter Course Name: ")
                if course_name not in course_data[course_data["student_id"]==ID]["course_name"].values:
                    print(f"{cf.RED}Course not found.{cf.RESET}")
                else:
                    idx = course_data[(course_data["student_id"]==ID) & (course_data["course_name"]==course_name)].index
                    course_data = course_data.drop(idx)
                    course_data.to_csv('data/courses.csv', index=False)
                    print(f"{cf.GREEN}You have been unenrolled from {course_name.upper()}.{cf.RESET}")

            case _:
                raise ValueError

    except ValueError:
        print(f"{cf.RED}Invalid Input. Please retry.{cf.RESET}")

    enter_prompt()

# ----- Lab 3 ----- Student Record Data Management

def student_records(ID):
    print("1. View All Students")
    print("2. Event Participation Analysis")
    print("3. My Events")
    try:
        choice = int(input("Enter Choice: "))
        clear()
        match choice:
            case 1:
                title("ALL STUDENTS")
                seperator()
                table = [[sid, student_data[sid]['name'], student_data[sid]['score']] for sid in student_data]
                print(tabulate(table, headers=['ID', 'Name', 'Score'], tablefmt='rounded_outline'))

            case 2:
                title("EVENT PARTICIPATION ANALYSIS")
                seperator()
                event_names = events_data['event_name'].unique()
                if len(event_names) < 2:
                    print(f"{cf.RED}Not enough events for analysis.{cf.RESET}")
                else:
                    for event in event_names:
                        ids = set(events_data[events_data['event_name']==event]['student_id'].values)
                        names = ', '.join(student_data[i]['name'] for i in ids if i in student_data)
                        print(f"{cf.BLUE}{event}{cf.RESET}: {names}")
                    seperator()

                    e1, e2 = event_names[0], event_names[1]
                    set1 = set(events_data[events_data['event_name']==e1]['student_id'].values)
                    set2 = set(events_data[events_data['event_name']==e2]['student_id'].values)

                    def ids_to_names(id_set):
                        result = ', '.join(student_data[i]['name'] for i in id_set if i in student_data)
                        return result if result else f'{cf.RED}None{cf.RESET}'

                    print(f"Common in both       : {ids_to_names(set1 & set2)}")
                    print(f"All participants     : {ids_to_names(set1 | set2)}")
                    print(f"Only in {e1:<12} : {ids_to_names(set1 - set2)}")
                    print(f"Only in {e2:<12} : {ids_to_names(set2 - set1)}")

            case 3:
                title("MY EVENTS")
                seperator()
                my_events = events_data[events_data['student_id']==ID]['event_name'].values
                if len(my_events) == 0:
                    print(f"{cf.RED}You are not enrolled in any events.{cf.RESET}")
                else:
                    for event in my_events:
                        print(f"{cf.GREEN}->{cf.RESET} {event}")

            case _:
                raise ValueError

    except ValueError:
        print(f"{cf.RED}Invalid Input. Please retry.{cf.RESET}")
    
    enter_prompt()


# ----- Lab 4 ----- Sorting and Searching of Student ID

def search_sort():
    print("1. Search by Student ID")
    print("2. Search by Name")
    print("3. View Sorted Student List")
    try:
        choice = int(input("Enter Choice: "))
        clear()
        match choice:
            case 1:
                title("SEARCH BY ID")
                seperator()
                target = int(input("Enter Student ID: "))
                id_list = list(student_data.keys())

                linear_i = -1
                for i in range(len(id_list)):
                    if id_list[i] == target:
                        linear_i = i
                        break

                sorted_ids = sorted(id_list)
                low, high, binary_i = 0, len(sorted_ids)-1, -1
                while low <= high:
                    mid = (low + high) // 2
                    if sorted_ids[mid] == target:
                        binary_i = mid
                        break
                    elif sorted_ids[mid] < target:
                        low = mid + 1
                    else:
                        high = mid - 1

                if linear_i != -1:
                    s = student_data[target]
                    print(f"{cf.GREEN}Student Found!{cf.RESET}")
                    seperator()
                    print(f"ID       : {target}")
                    print(f"Name     : {s['name']}")
                    print(f"Score    : {s['score']}")
                    seperator()
                    print(f"{cf.GREEN}Linear Search: Position {linear_i+1} (unsorted){cf.RESET}")
                    print(f"{cf.GREEN}Binary Search: Position {binary_i+1} (sorted){cf.RESET}")
                else:
                    print(f"{cf.RED}No student found with ID {target}.{cf.RESET}")

            case 2:
                title("SEARCH BY NAME")
                seperator()
                query = input("Enter Name: ").strip().lower()
                matches = [(sid, data) for sid, data in student_data.items() if query in data['name'].lower()]

                if not matches:
                    print(f"{cf.RED}No students found matching '{query}'.{cf.RESET}")
                else:
                    print(f"{cf.GREEN}Found {len(matches)} student(s) matching '{query}':{cf.RESET}")
                    seperator()
                    table = [[sid, data['name'], data['score']] for sid, data in matches]
                    print(tabulate(table, headers=['ID', 'Name', 'Score'], tablefmt='rounded_outline'))

            case 3:
                title("SORTED STUDENT LIST")
                seperator()
                # Bubble Sort by ID
                id_list = list(student_data.keys())
                n = len(id_list)
                for i in range(n):
                    for j in range(0, n-i-1):
                        if id_list[j] > id_list[j+1]:
                            id_list[j], id_list[j+1] = id_list[j+1], id_list[j]

                table = [[sid, student_data[sid]['name'], student_data[sid]['score']] for sid in id_list]
                print(tabulate(table, headers=['ID', 'Name', 'Score'], tablefmt='rounded_outline'))

            case _:
                raise ValueError

    except ValueError:
        print(f"{cf.RED}Invalid Input. Please retry.{cf.RESET}")

    enter_prompt()


# ----- Lab 5 ----- Fee Calculation - Tuition, Hostel and Transport

def calculate_fees(tuition_fees, hostel_fees=0, transport_fees=0, scholarship=0):
    total_fees = tuition_fees+hostel_fees+transport_fees
    final_fees = max(0, total_fees-scholarship)
    return final_fees

def fee_management(ID):
    global student_fees
    while True:
        title("FEE MANAGEMENT")
        seperator()
        print("1. View Fees")
        print("2. Update Fees")
        print("3. Back")
        try:
            choice = int(input("Enter Choice: "))
            clear()
            match choice:
                case 1:
                    title("FEES")
                    seperator()
                    row = student_fees[student_fees['student_id'] == ID]
                    if row.empty:
                        print(f"{cf.RED}No fee record found for your ID.{cf.RESET}")
                    else:
                        r = row.iloc[0]
                        total = r['tuition'] + r['hostel'] + r['transport']
                        final = calculate_fees(r['tuition'], r['hostel'], r['transport'], r['scholarship'])
                        print(f"Tuition Fee   : ₹{r['tuition']}")
                        print(f"Hostel Fee    : ₹{r['hostel']}")
                        print(f"Transport Fee : ₹{r['transport']}")
                        print(f"Scholarship   : ₹{r['scholarship']}")
                        seperator()
                        print(f"Subtotal      : ₹{total}")
                        print(f"{cf.GREEN}Total Payable Amount is ₹{final}{cf.RESET}.")

                case 2:
                    title("UPDATE FEES")
                    seperator()
                    print(f"{cf.YELLOW}Leave blank to keep current value.{cf.RESET}")

                    fields = ['tuition', 'hostel', 'transport', 'scholarship']

                    # If no record exists yet, create one
                    if ID not in student_fees['student_id'].values:
                        student_fees = pd.concat([student_fees, pd.DataFrame([{'student_id': ID, 'tuition': 0, 'hostel': 0, 'transport': 0, 'scholarship': 0}])], ignore_index=True)

                    for field in fields:
                        val = input(f"  {field.capitalize()} Fee: ").strip()
                        if val != '':
                            student_fees.loc[student_fees['student_id'] == ID, field] = int(val)
                            student_fees.to_csv('data/fees.csv', index=False)

                    print(f"{cf.GREEN}Fees updated successfully.{cf.RESET}")

                case 3:
                    return

                case _:
                    raise ValueError

        except ValueError:
            print(f"{cf.RED}Invalid Input. Please retry.{cf.RESET}")
        
        enter_prompt()


# ----- Lab 6 ----- File Handling: Placed at the top of the file to load all data upon start of program execution.


# ----- Lab 7 ----- Directory Scanning

class EmptyFolderError(Exception):
    pass

def scan_directory():
    path = input("Enter directory path to scan: ").strip()
    seperator()
    try:
        if not os.path.exists(path):
            raise FileNotFoundError(f"Path does not exist: {path}")
        
        print(f"{cf.BLUE}Scanning: {path}{cf.RESET}\n")
        for root, dirs, files in os.walk(path):
            level = root.replace(path, '').count(os.sep)
            indent = '    ' * level
            print(f"{cf.YELLOW}{indent}{os.path.basename(root)}/{cf.RESET}")
            for f in files:
                print(f"{cf.RESET}    {indent}{f}")
            if not files and not dirs:
                raise EmptyFolderError(f"Empty folder detected: {root}")

    except FileNotFoundError as e:
        print(f"{cf.RED}Error: {e}{cf.RESET}")
    except EmptyFolderError as e:
        print(f"{cf.ORANGE}Warning: {e}{cf.RESET}")
    except Exception as e:
        print(f"{cf.RED}Unexpected Error: {e}{cf.RESET}")
    
    enter_prompt()


# ----- Lab 8 ----- Using NumPy to analyize student data

def performance_analytics():
    if len(student_data) == 0:
        print(f"{cf.RED}No student data found.{cf.RESET}")
        enter_prompt()
        return

    scores = np.array([student_data[sid]['score'] for sid in student_data if 0<=student_data[sid]['score']<=100])
    names  = [student_data[sid]['name'] for sid in student_data]

    # NumPy Stats
    title("SCORE STATISTICS")
    seperator()
    print(f"  Mean   : {np.mean(scores):.2f}")
    print(f"  Median : {np.median(scores):.2f}")
    print(f"  Mode   : {int(pd.Series(scores).mode()[0])}")
    print(f"  Std Dev: {np.std(scores):.2f}")
    seperator()

    fig, axes = plt.subplots(1, 3, figsize=(16, 5))
    fig.suptitle("Student Performance Analytics", fontsize=14)

    # Graph 1: Score distribution
    axes[0].hist(scores, bins=10, color='steelblue', edgecolor='black')
    axes[0].axvline(np.mean(scores), color='red', linestyle='--', label=f'Mean: {np.mean(scores):.1f}')
    axes[0].axvline(np.median(scores), color='orange', linestyle='--', label=f'Median: {np.median(scores):.1f}')
    axes[0].set_title("Score Distribution")
    axes[0].set_xlabel("Score")
    axes[0].set_ylabel("No. of Students")
    axes[0].legend()

    # Graph 2: Grade distribution
    grade_counts = {}
    for score in scores:
        grade, _ = grade_and_remark(score)
        # strip color codes
        clean = re.sub(r'\033\[[0-9;]*m', '', grade)
        grade_counts[clean] = grade_counts.get(clean, 0) + 1
    axes[1].pie(grade_counts.values(), labels=grade_counts.keys(), autopct='%1.1f%%', startangle=90)
    axes[1].set_title("Grade Distribution")

    # Graph 3: Course enrollment bar chart
    if len(course_data) > 0:
        enrollment = course_data.groupby('course_name')['student_id'].count()
        axes[2].bar(enrollment.index, enrollment.values, color='mediumseagreen', edgecolor='black')
        axes[2].set_title("Course Enrollment")
        axes[2].set_xlabel("Course")
        axes[2].set_ylabel("No. of Students")
        axes[2].tick_params(axis='x', rotation=30)
    else:
        axes[2].text(0.5, 0.5, 'No enrollment data', ha='center', va='center')
        axes[2].set_title("Course Enrollment")

    plt.tight_layout()
    plt.show()
    enter_prompt()


# ----- MENU ----- 

def menu(ID):
    clear()
    print(f"{cf.BLUE}[{student_data[ID]['name'].upper()}] SELECT OPTION{cf.RESET}")
    seperator()
    print('1. View Profile')
    print('2. Course Enrollment')
    print('3. Student Records')
    print('4. Search & Sort')
    print('5. Manage College Fees')
    print('6. Directory Scanner')
    print('7. Performance Analytics')
    print('8. Exit')

    try:
        choice = int(input("Enter Choice: "))
        clear()
        match choice:
            case 1:
                title("STUDENT PROFILE")
                seperator()
                view_profile(ID)
            case 2:
                title("COURSE ENROLLMENT")
                seperator()
                course_enrollment(ID)
            case 3:
                title("STUDENT RECORDS")
                seperator()
                student_records(ID)
            case 4:
                title("SEARCH & SORT")
                seperator()
                search_sort()
            case 5:
                fee_management(ID)
            case 6:
                title("DIRECTORY SCAN")
                seperator()
                scan_directory()
            case 7:
                title("STUDENT PERFORMANCE ANALYTICS")
                seperator()
                performance_analytics()
            case 8:
                print("Exiting...")
                time.sleep(1.5)
                return False
            case _:
                raise ValueError
        return True
    except ValueError:
        print(f"{cf.RED}Invalid Input. Please retry.{cf.RESET}")
        enter_prompt()
        return True


# ----- MAIN FUNCTION -----

def main():
    seperator()
    print(f'{cf.BLUE}STUDENT PORTAL{cf.RESET}')
    seperator()
    ID = login()
    if ID is False: return
    time.sleep(1.5)
    
    while menu(ID):
        clear()
        continue


if __name__=='__main__':
    clear()
    main()