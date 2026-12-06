/* =====================================================================
 *  RASTREADOR GPS - LOS 5 PEDAZOS QUE TIENES QUE PEGAR EN main.c
 *
 *  Abre:  GPS_TRACKER > Core > Src > main.c
 *  Busca con Ctrl+F cada marca (por ejemplo  USER CODE BEGIN Includes )
 *  y pega el pedazo en la linea vacia que hay ENTRE el BEGIN y el END.
 *  No borres las lineas BEGIN / END: son las que protegen tu codigo.
 * ===================================================================== */


/* ---------------------------------------------------------------------
 *  PEDAZO 1  ->  entre  USER CODE BEGIN Includes  y  USER CODE END Includes
 * --------------------------------------------------------------------- */
#include <string.h>


/* ---------------------------------------------------------------------
 *  PEDAZO 2  ->  entre  USER CODE BEGIN PV  y  USER CODE END PV
 *  (las "cajitas" donde guardamos cosas)
 * --------------------------------------------------------------------- */
uint8_t letra;                 // la ultima letra que llego del GPS
char armando[100];             // aqui vamos armando la frase, letra por letra
int  posicion = 0;             // cuantas letras lleva 'armando'
char frase_lista[100];         // una frase completa, lista para mandar al PC
volatile int hay_frase = 0;    // 1 = hay una frase nueva esperando


/* ---------------------------------------------------------------------
 *  PEDAZO 3  ->  entre  USER CODE BEGIN 2  y  USER CODE END 2
 *  (se ejecuta UNA vez, al arrancar)
 * --------------------------------------------------------------------- */
  char saludo[] = "Rastreador GPS listo\r\n";
  HAL_UART_Transmit(&huart3, (uint8_t *)saludo, strlen(saludo), 100);

  // "USART6, avisame cuando llegue 1 letra del GPS"
  HAL_UART_Receive_IT(&huart6, &letra, 1);


/* ---------------------------------------------------------------------
 *  PEDAZO 4  ->  entre  USER CODE BEGIN 3  y  USER CODE END 3
 *  (esta DENTRO del while(1): se repite para siempre)
 * --------------------------------------------------------------------- */
    if (hay_frase == 1)
    {
      // mandar la frase al PC por el cable USB (USART3)
      HAL_UART_Transmit(&huart3, (uint8_t *)frase_lista, strlen(frase_lista), 100);
      HAL_UART_Transmit(&huart3, (uint8_t *)"\r\n", 2, 100);

      HAL_GPIO_TogglePin(GPIOB, GPIO_PIN_0);   // LED verde parpadea = llegan datos
      hay_frase = 0;                           // listo, esperamos la siguiente
    }


/* ---------------------------------------------------------------------
 *  PEDAZO 5  ->  entre  USER CODE BEGIN 4  y  USER CODE END 4
 *  Esta funcion NO la llamas tu: el STM32 la llama solito cada vez
 *  que llega una letra del GPS (eso es una INTERRUPCION).
 * --------------------------------------------------------------------- */
void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart)
{
  if (huart->Instance == USART6)               // solo si la letra vino del GPS
  {
    if (letra == '\n')                         // Enter = se termino la frase
    {
      armando[posicion] = '\0';                // cerrar el texto
      if (hay_frase == 0)                      // si el main ya mando la anterior...
      {
        strcpy(frase_lista, armando);          // ...pasarla en limpio
        hay_frase = 1;                         // y levantar la mano
      }
      posicion = 0;                            // empezar una frase nueva
    }
    else if (letra != '\r' && posicion < 99)   // cualquier otra letra: guardarla
    {
      armando[posicion] = letra;
      posicion = posicion + 1;
    }

    HAL_UART_Receive_IT(&huart6, &letra, 1);   // "avisame con la siguiente letra"
  }
}

// Si se pierde una letra (error), volvemos a escuchar para no quedar sordos
void HAL_UART_ErrorCallback(UART_HandleTypeDef *huart)
{
  if (huart->Instance == USART6)
  {
    posicion = 0;
    HAL_UART_Receive_IT(&huart6, &letra, 1);
  }
}
