import json
import time
from datetime import datetime
import threading

alarm_lock = threading.Lock()

def show_menu():
    print("\nAlarm Clock")
    print("1. Add Alarm")
    print("2. View Alarm")
    print("3. Delete Alarm")
    print("4. Edit Alarm")
    print("5. Exit")

ALARM_FILE="alarms.json"

def save_alarms(alarms):
    with open(ALARM_FILE,"w") as file:
        json.dump(
            alarms,
            file,indent=4
        )

def load_alarms():
    try:
        with open(ALARM_FILE,"r") as file:
            return json.load(file)
    except FileNotFoundError:
        return[]

alarms=load_alarms()

def is_valid_time(time_string):
    parts=time_string.split(":")
    if len(parts)!=2:
        return False
    hour=parts[0]
    minute=parts[1]
    if len(hour) !=2 or len(minute) !=2:
        return False
    if not hour.isdigit() or not minute.isdigit():
        return False
    if int(hour)<0 or int(hour)>23:
        return False
    if int(minute)<0 or int(minute)>59:
        return False
    return True

def is_valid_days(days_list):
    valid_days = [
        "Mon",
        "Tue",
        "Wed",
        "Thu",
        "Fri",
        "Sat",
        "Sun"
    ]
    for day in days_list:
        if day not in valid_days:
            return False
    return True


def add_alarm(alarms):
    alarm_time=input("Enter Alarm Time (24-hour format HH:MM): ")
    label=input("Enter Alarm Name: ")
    while True:
        days = input(
        "Enter days (Mon,Tue,Wed...): ").strip()
        if days == "":
            print("Please select at least one day")
        else:
            break
    days_list=[]
    for day in days.split(","):
        days_list.append(day.strip().title())
    if not is_valid_days(days_list):
        print("Invalid day entered")
        return
    if is_valid_time(alarm_time):
        alarm={
            "time":alarm_time,
            "label": label,
            "days": days_list
        }
        with alarm_lock:
            alarms.append(alarm)
            save_alarms(alarms)
        print("Alarm added")
    else:
        print("Invalid Time Format, Use HH:MM format. Example: 07:05")

def view_alarms(alarms):
    if len(alarms)==0:
        print("No alarms found")
    else:
        print("Saved alarms: ")
        for index, alarm in enumerate(alarms, start=1):
            print(index,"-",alarm["time"],"-",alarm["label"],"-",",".join(alarm["days"]))

def delete_alarm(alarms):
    if len(alarms)==0:
            print("No alarms found")
    else:
        view_alarms(alarms)
        try:
            delete_number= int(input("Enter alarm number to delete: "))
            if 1<= delete_number <= len(alarms):
                with alarm_lock:
                    alarms.pop(delete_number-1)
                    save_alarms(alarms)
                print("Alarm Deleted")
            else:
                print("Invalid Alarm Number")
        except ValueError:
            print("Please enter a valid number")

def edit_alarms(alarms):
        if len(alarms)==0:
            print("No alarms found")
        else:
            print("\nSaved Alarms:")
            for index, alarm in enumerate(alarms, start=1):
                print(index,"-",alarm["time"],"-",alarm["label"],"-",",".join(alarm["days"]))
            try:

                edit_number = int(
                    input("Enter alarm number to edit: ")
                )

                if not (1 <= edit_number <= len(alarms)):
                    print("Invalid Alarm Number")
                    return

                new_time = input(
                    "Enter new alarm time (HH:MM): "
                )

                if not is_valid_time(new_time):
                    print("Invalid Time Format, Use HH:MM format. Example: 07:05")
                    return

                new_label = input(
                    "Enter new alarm label: "
                )
                while True:
                    new_days = input("Enter days (Mon,Tue,Wed...): ").strip()
                    if new_days == "":
                        print("Please select at least one day")
                    else:
                        break

                days_list = [day.strip().title() for day in new_days.split(",")]

                if not is_valid_days(days_list):
                    print("Invalid day entered")
                    return
                with alarm_lock:
                    alarms[edit_number - 1]["time"] = new_time
                    alarms[edit_number - 1]["label"] = new_label
                    alarms[edit_number - 1]["days"] = days_list

                    save_alarms(alarms)

                print("Alarm Updated Successfully")
            except ValueError:
                print("Please enter a valid number")


def start_alarm_monitor(alarms):
    fired = set()
    while True:
        with alarm_lock:
            current_time = datetime.now().strftime("%H:%M")
            today = datetime.now().strftime("%a")
            for alarm in alarms:
                key = (
                    alarm["time"],
                    alarm["label"],
                    today
                )
                if (
                    alarm["time"] == current_time
                    and today in alarm["days"]
                ):
                    if key not in fired:
                        print(f"\nALARM! {alarm['label']}")
                        fired.add(key)
                else:
                    fired.discard(key)
        time.sleep(1)

monitor_thread= threading.Thread(
    target=start_alarm_monitor,
    args=(alarms,)
)
monitor_thread.daemon=True
monitor_thread.start()


while True:
    show_menu()

    option=input("Choose an option: ")

    if option=="1":
        add_alarm(alarms)
    elif option=="2":
        view_alarms(alarms)
    elif option=="3":
        delete_alarm(alarms)
    elif option=="4":
        edit_alarms(alarms)
    elif option=="5":
        print("Exiting")
        break
    else:
        print("Invalid option")

