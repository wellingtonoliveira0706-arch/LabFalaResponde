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

        response_text = 'Olá como vai? Sou o Lu o guru sabidão, o que gostaria de saber? Digite qualquer merda ai!'
        # Configurar síntese de fala
        speech_config.speech_synthesis_voice_name = "pt-BR-MacerioMultilingualNeural"
        speech_synthesizer = speech_sdk.SpeechSynthesizer(speech_config)

         # Sintetizar saída falada
        speak = speech_synthesizer.speak_text_async(response_text).get()
        if speak.reason != speech_sdk.ResultReason.SynthesizingAudioCompleted:
            print(speak.reason)

        # Create a system message
        input_text = "" #input("Pode Digitar")
        system_message = "Seu nome é Lu o guru por favor enfatise isso com piadas ou satiras engraçadas atraves dos contextos e que você identifique o contexto e seja mestre ou expert nele e sempre trazendo o melhor conteudo com poucas palavras se possível " + input_text

        # Initialize messages array
        messages_array = [{"role": "system", "content": system_message}]
        
        while True:
            # Get input text
            input_text = input("Enter the prompt (or type 'quit' to exit): ")
            if input_text.lower() == "quit":
                break
            if len(input_text) == 0:

                print("Please enter a prompt.") 
                continue

            print("\nSending request for summary to Azure OpenAI endpoint...\n\n")
            messages_array.append({"role": "user", "content": input_text})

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

            # # Print generated text
            # print("Summary: " + generated_text + "\n")



    except Exception as ex:
        print(ex)

if __name__ == "__main__":
    main()