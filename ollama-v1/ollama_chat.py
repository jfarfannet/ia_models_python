import requests
import json
import sys

class OllamaChat:
    def __init__(self, base_url="http://localhost:11434", model="llama2"):
        """
        Inicializa la aplicación de chat con Ollama
        
        Args:
            base_url: URL base de Ollama (default: http://localhost:11434)
            model: Nombre del modelo a usar (default: llama2)
        """
        self.base_url = base_url
        self.model = model
        self.conversation_history = []
    
    def list_models(self):
        """Lista todos los modelos disponibles en Ollama"""
        try:
            response = requests.get(f"{self.base_url}/api/tags")
            if response.status_code == 200:
                models = response.json().get("models", [])
                return [model["name"] for model in models]
            return []
        except requests.exceptions.RequestException as e:
            print(f"Error al conectar con Ollama: {e}")
            return []
    
    def generate(self, prompt, stream=True):
        """
        Genera una respuesta usando el modelo de Ollama
        
        Args:
            prompt: El texto de entrada para el modelo
            stream: Si True, imprime la respuesta en tiempo real
        """
        url = f"{self.base_url}/api/generate"
        
        data = {
            "model": self.model,
            "prompt": prompt,
            "stream": stream
        }
        
        try:
            response = requests.post(url, json=data, stream=stream)
            
            if stream:
                full_response = ""
                for line in response.iter_lines():
                    if line:
                        json_response = json.loads(line)
                        chunk = json_response.get("response", "")
                        full_response += chunk
                        print(chunk, end="", flush=True)
                        
                        if json_response.get("done", False):
                            print()  # Nueva línea al final
                            return full_response
            else:
                result = response.json()
                return result.get("response", "")
                
        except requests.exceptions.RequestException as e:
            print(f"Error en la solicitud: {e}")
            return None
    
    def chat(self, message):
        """
        Mantiene una conversación con contexto
        
        Args:
            message: Mensaje del usuario
        """
        url = f"{self.base_url}/api/chat"
        
        self.conversation_history.append({
            "role": "user",
            "content": message
        })
        
        data = {
            "model": self.model,
            "messages": self.conversation_history,
            "stream": True
        }
        
        try:
            response = requests.post(url, json=data, stream=True)
            
            full_response = ""
            for line in response.iter_lines():
                if line:
                    json_response = json.loads(line)
                    
                    if "message" in json_response:
                        chunk = json_response["message"].get("content", "")
                        full_response += chunk
                        print(chunk, end="", flush=True)
                    
                    if json_response.get("done", False):
                        print()
                        break
            
            self.conversation_history.append({
                "role": "assistant",
                "content": full_response
            })
            
            return full_response
            
        except requests.exceptions.RequestException as e:
            print(f"Error en la solicitud: {e}")
            return None
    
    def reset_conversation(self):
        """Reinicia el historial de conversación"""
        self.conversation_history = []
        print("Conversación reiniciada.")


def main():
    print("=== Chat con Ollama ===\n")
    
    # Inicializar la aplicación
    app = OllamaChat(model="llama2")  # Cambia el modelo según tengas instalado
    
    # Listar modelos disponibles
    print("Buscando modelos disponibles...")
    models = app.list_models()
    
    if not models:
        print("No se pudo conectar con Ollama o no hay modelos instalados.")
        print("Asegúrate de que Ollama esté ejecutándose (ollama serve)")
        print("Y que tengas al menos un modelo instalado (ollama pull llama2)")
        sys.exit(1)
    
    print(f"Modelos disponibles: {', '.join(models)}\n")
    
    # Seleccionar modelo
    if models:
        app.model = models[0]
        print(f"Usando modelo: {app.model}\n")
    
    print("Comandos especiales:")
    print("  /reset - Reiniciar conversación")
    print("  /models - Listar modelos")
    print("  /change <modelo> - Cambiar modelo")
    print("  /exit - Salir\n")
    
    # Bucle principal de chat
    while True:
        try:
            user_input = input("Tú: ").strip()
            
            if not user_input:
                continue
            
            if user_input == "/exit":
                print("¡Hasta luego!")
                break
            
            elif user_input == "/reset":
                app.reset_conversation()
                continue
            
            elif user_input == "/models":
                models = app.list_models()
                print(f"Modelos disponibles: {', '.join(models)}")
                continue
            
            elif user_input.startswith("/change "):
                new_model = user_input.split(" ", 1)[1]
                app.model = new_model
                app.reset_conversation()
                print(f"Modelo cambiado a: {new_model}")
                continue
            
            # Enviar mensaje al modelo
            print("Asistente: ", end="", flush=True)
            app.chat(user_input)
            print()
            
        except KeyboardInterrupt:
            print("\n¡Hasta luego!")
            break
        except Exception as e:
            print(f"\nError: {e}")


if __name__ == "__main__":
    main()