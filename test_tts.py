from tts_engine import generate_audio

test_text = "Welcome to DataPulse. Your data has been analyzed successfully. A strong positive correlation was detected between sleep hours and GPA."

generate_audio(test_text, "test_output.mp3")
print("Audio generated successfully!")