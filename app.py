from flask import Flask, render_template, request, jsonify, send_file
import gtts
import openai
import os
import uuid

app = Flask(__name__)

# Set your OpenAI API key here
openai.api_key = os.getenv('OPENAI_API_KEY')  # Make sure to set this environment variable

@app.route("/")
def hello_world():
    return render_template("index.html", title="Script Writer with TTS")

@app.route("/generate_outlines", methods=["POST"])
def generate_outlines():
    data = request.json
    style = data.get('style')  # narrative or non-fiction
    type_ = data.get('type')  # comedy or drama or custom
    tenor = data.get('tenor')  # mature
    ideas = data.get('ideas')  # free text

    prompt = f"Generate 5 story outlines in {style} style, {type_} type, {tenor} tenor. User ideas: {ideas}. Each outline should be a brief summary."

    try:
        response = openai.Completion.create(
            engine="text-davinci-003",
            prompt=prompt,
            max_tokens=500,
            n=1
        )
        outlines = response.choices[0].text.strip().split('\n\n')[:5]  # Split into 5 outlines
        return jsonify({"outlines": outlines})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/generate_script", methods=["POST"])
def generate_script():
    data = request.json
    outline = data.get('outline')

    prompt = f"Generate a full script based on this outline: {outline}. Make it suitable for narration."

    try:
        response = openai.Completion.create(
            engine="text-davinci-003",
            prompt=prompt,
            max_tokens=1000,
            n=1
        )
        script = response.choices[0].text.strip()
        return jsonify({"script": script})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/speak", methods=["POST"])
def speak():
    data = request.json
    script = data.get('script')

    filename = f"static/audio/{uuid.uuid4()}.mp3"
    os.makedirs("static/audio", exist_ok=True)

    tts = gtts.gTTS(script, lang='en', tld='com.au')  # Male-like voice
    tts.save(filename)

    return jsonify({"audio_url": filename})


@app.route("/voice_chat", methods=["POST"])
def voice_chat():
    data = request.json
    user_msg = data.get('message')
    if not user_msg:
        return jsonify({"error": "no message provided"}), 400

    # simple chat completion
    try:
        resp = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "user", "content": user_msg}
            ]
        )
        bot_text = resp.choices[0].message.content.strip()

        filename = f"static/audio/{uuid.uuid4()}.mp3"
        os.makedirs("static/audio", exist_ok=True)
        tts = gtts.gTTS(bot_text, lang='en', tld='com.au')
        tts.save(filename)

        return jsonify({"response": bot_text, "audio_url": filename})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host='0.0.0.0', debug=True)
