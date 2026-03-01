from flask import jsonify, request, Flask

from main.main_API import *
resume_check_api = Flask(__name__)

@resume_check_api.route("/health",methods=['GET'])
def health():
    try:
        return jsonify({"message": f"{Config.app_key} is running"}), 200
    except Exception as e:
        return jsonify({"error":str(e)}),400

@resume_check_api.route("/",methods=['POST'])
def upload_file():
    try:
        file = request.files['file']
        return resume_file_check(file)
    except Exception as e:
        return jsonify({"error":str(e)}),400
if __name__ == "__main__":
    resume_check_api.run(host='0.0.0.0', port=5000)