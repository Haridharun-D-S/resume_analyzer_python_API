import re,json
from spacy.lang.en.stop_words import STOP_WORDS
from flask import jsonify

from utils.config import Config

def filename_and_content_check(file):

    file.filename= file.filename.strip() # Removes leading and trailing spaces and other escape characters from file name
    if file.filename == "": # Check if the file name is empty
        return jsonify({"error": "File can't be found"}), 400
    elif file.filename.lower().split('.')[-1] != "txt": # Extension always comes at last. Therefore, use reverse indexing to check for file extension
        return jsonify({"error":"File type not supported"}), 400
    else :
        return None # Returns a null response if no errors are found

def save_and_load_local(file):
    file.save(file.filename) # Saves the uploaded file locally before running any process
    with open(file.filename, "r") as f: # Opens the locally stored file in read mode
        file_content = f.read()
    return file_content # The file contents are returned as string for further processing.

def words_splitter(file_content):
    return re.split(r'[.,; \n\t]+', file_content) # Words are split by delimiters and escape characters. Identifying words are important for text processing and to ignore empty or unwanted values

def resume_words_checker(words_in_resume):
    if len(words_in_resume) == 0: # Checks for empty resume file
        resume_warning = ""
        status = 0
    elif len(words_in_resume) <= 30: # Checks for files with too short content
        resume_warning = "Provided resume is too short"
        status = 1
    elif len(words_in_resume) >= 200: # Checks for files with too much content
        resume_warning = "Provided resume is too long"
        status = 1
    else:
        resume_warning = ""
        status = 1
    return resume_warning,status

def skill_hobby_check(words_in_resume):
    skill_set = [] # To track skills specified in resume
    hobby_set = [] # To track hobbies specified in resume
    location = "No location found" # To store location of user. Updated if a location is found in resume.
    location_flag = False
    for word in words_in_resume: # Traverse each word from the words[] list.
        word = word.lower() # Convert to lower case for case-insensitive matching
        if word in Config.skills: # Checks if the word matches any skill set required. Previously loaded from config.py
            skill_set.append(word) # Appends the skill to the list
        if word in Config.hobbies: # Checks if word is a hobby. Previously loaded from config.py
            hobby_set.append(word) # Appends the hobby to the list
        if word in Config.locations: # Loads and checks if a location is specified
            location = word

    skill_set = list(set(skill_set)) # Unique skills only, to avoid counting multiple words. "Example: I'm a python developer. I have worked in python projects" // ['python', 'python']
    hobby_set = list(set(hobby_set)) # Unique hobbies only
    score =  len(skill_set)/ len(Config.skills) * 100 # Calculate score based on total skills to required skills.

    if score == 0: # Returns score as zero if user didn't have any required skills or didn't specify a skill
        skill_warning = "User didn't specify any skill"
    elif score < 50: # Returns when not enough skills have been specified.
        skill_warning = "User doesn't have enough skills"
    else:
        skill_warning = ""

    return skill_warning,skill_set,score,hobby_set,location,location_flag

def key_words_counter(words_in_resume):
    count = 0
    unwanted_words = STOP_WORDS
    for word in words_in_resume:
        if not(word.lower() in unwanted_words):
            count = count + 1
    return count

def save_result_json(**data):
    with open("result.json", "w") as f:
        json.dump(data, f, indent=4)

def resume_file_check(file):
    try:

        error =  filename_and_content_check(file)
        if error is not None:
            raise Exception (error)

        file_content = save_and_load_local(file)

        words_in_resume = words_splitter(file_content)

        resume_warning,status = resume_words_checker(words_in_resume)
        if status == 0:
            raise Exception("File can't be read")

        skill_warning,skill_set,score,hobby_set,location,location_flag = skill_hobby_check(words_in_resume)

        location_warning = ""
        if location_flag:
            location_warning = "No location found"

        word_value = key_words_counter(words_in_resume)

        save_result_json(total_word_count=len(words_in_resume),key_word_count=word_value,skill_set_found=skill_set,score=score,location=location,hobby_set=hobby_set,warning = [resume_warning, location_warning, skill_warning])

        return jsonify({"resume_report": {"total_word_count": len(words_in_resume),"key_word_count": word_value,"skill_set_found": skill_set,"score": score,"location": location,"hobby_set": hobby_set,"warnings": [resume_warning, location_warning,skill_warning]}}), 200

    except Exception as e:

        return jsonify({"status":"error","message":str(e)}),500

