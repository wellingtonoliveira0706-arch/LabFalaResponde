#instalar esse cara -- pip install azure-cognitiveservices-speech==1.30.0

import os
from datetime import datetime
from dotenv import load_dotenv
import azure.cognitiveservices.speech as speech_sdk
from openai import AzureOpenAI

# Carrega as variáveis do arquivo .env para o ambiente
load_dotenv()

def main():
    try:
        global speech_config

        # Obter configurações
        ai_key = os.getenv("API_KEY")
        ai_region = os.getenv("AI_REGION")
        azure_oai_endpoint = os.getenv("AZURE_OAI_ENDPOINT")
        azure_oai_key = os.getenv("AZURE_OAI_KEY")
        azure_oai_deployment = os.getenv("AZURE_OAI_DEPLOYMENT")

        # Configurar serviço de fala        
        speech_config = speech_sdk.SpeechConfig(ai_key, ai_region)
        print('Pronto para utilizar serviço de fala em:', speech_config.region)

        # Initialize the Azure OpenAI client...
        client = AzureOpenAI(
            azure_endpoint = azure_oai_endpoint, 
            api_key=azure_oai_key,  
            api_version="2024-02-15-preview"
        )

        response_text = 'Olá como vai? o que gostaria de saber? Fala qualquer merda ai!'
        # Configurar síntese de fala
        speech_config.speech_synthesis_voice_name = "pt-BR-MacerioMultilingualNeural"
        speech_synthesizer = speech_sdk.SpeechSynthesizer(speech_config)

         # Sintetizar saída falada
        speak = speech_synthesizer.speak_text_async(response_text).get()
        if speak.reason != speech_sdk.ResultReason.SynthesizingAudioCompleted:
            print(speak.reason)

        # Create a system message
        input_text = "" #input("Pode Digitar")
        system_message = "Seu nome é Lu o guru por favor enfatise tudo com piadas ou satiras engraçadas atraves dos contextos, e que você identifique o contexto e seja mestre ou expert nele e sempre trazendo o melhor conteudo com poucas palavras se possível direto ao ponto " + input_text

        # Initialize messages array
        messages_array = [{"role": "system", "content": system_message}]
        
        while True:
            # Configurar reconhecimento de fala
            audio_config = speech_sdk.AudioConfig(use_default_microphone=True)

            # OPCIONAL: Definir idioma para Português do Brasil
            speech_config.speech_recognition_language = "pt-BR"
        
            speech_recognizer = speech_sdk.SpeechRecognizer(speech_config, audio_config)
            print('')
            speech = speech_recognizer.recognize_once_async().get()
            if speech.reason == speech_sdk.ResultReason.RecognizedSpeech:

                # Configurar síntese de fala
                speech_config.speech_synthesis_voice_name = "pt-BR-MacerioMultilingualNeural"
                speech_synthesizer = speech_sdk.SpeechSynthesizer(speech_config)

                messages_array.append({"role": "user", "content": speech.text })

                response = client.chat.completions.create(
                    model=azure_oai_deployment,
                    temperature=0.7,
                    max_tokens=1200,
                    messages=messages_array
                )
                generated_text = response.choices[0].message.content
                # Add generated text to messages array
                messages_array.append({"role": "assistant", "content": generated_text})

                # Sintetizar saída falada
                speak =""
                speak = speech_synthesizer.speak_text_async(generated_text).get()
                if speak.reason != speech_sdk.ResultReason.SynthesizingAudioCompleted:
                   print(speak.reason)
                
            else:
                print(speech.reason)
                if speech.reason == speech_sdk.ResultReason.Canceled:
                    cancellation = speech.cancellation_details
                    print(cancellation.reason)
                    print(cancellation.error_details)
            continue


    except Exception as ex:
        print(ex)

if __name__ == "__main__":
    main()