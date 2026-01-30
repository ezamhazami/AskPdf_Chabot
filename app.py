from flask import Flask,render_template,request,jsonify
import tempfile
import os 
from PdfChatbot import askPdf

app=Flask(__name__)

UPLOAD_FOLDER="uploads"
os.makedirs(UPLOAD_FOLDER,exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

#html
@app.route("/PdfChatbot")
def PdfChabot():
    return render_template("PdfChatbot.html")

#function
@app.route("/ask",methods=["POST"])
def askpdf():
    try:
        if 'pdf' not in request.files:
            return jsonify({"error":"No PDF file uploaded"})
        
        pdf_file=request.files['pdf']
        question=request.form.get('question','').strip()

        if pdf_file.filename=="":
            return jsonify({"error":"No Pdf file selected"})
        
        if not question:
            return jsonify({"error":"No Question provided"})
        
        if pdf_file and pdf_file.filename.lower().endswith('.pdf'):
            # Save uploaded file temporarily
            with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as temp_file:
                pdf_file.save(temp_file.name)
                temp_path = temp_file.name
            
            try:
                # Process the PDF and get answer
                result = askPdf(temp_path, question)
                return jsonify({"answer": result})
            finally:
                # Clean up temporary file
                try:
                    os.unlink(temp_path)
                except:
                    pass
        else:
            return jsonify({"error": "Please upload a valid PDF file"})
    except Exception as e:
        return jsonify({"error":f"Server error : {str(e)}"})
    
if __name__=="__main__":
    app.run(debug=True)