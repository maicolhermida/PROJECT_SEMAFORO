/* USER CODE BEGIN Header */
/**
  ******************************************************************************
  * @file    main.c
  * @brief   Rastreador GPS: el STM32 lee el modulo GPS y le manda al PC
  *          las frases de posicion ($GPGGA y $GPRMC).
  *
  *  Placa : NUCLEO-H753ZI
  *  GPS   : NEO-6M (o cualquiera que hable NMEA a 9600 baudios)
  *
  *  Conexiones:
  *     GPS TX  --->  D0 (PG9  = USART6_RX)   <- el STM32 ESCUCHA aqui
  *     GPS RX  --->  D1 (PG14 = USART6_TX)   (opcional, casi no se usa)
  *     GPS VCC --->  3V3  (o 5V si tu modulo lo pide)
  *     GPS GND --->  GND
  *
  *  Hacia el PC: el mismo cable USB del ST-LINK (USART3 = COM1 del BSP),
  *  a 115200 baudios. En Windows aparece como "STMicroelectronics
  *  STLink Virtual COM Port (COMx)". Python lee ese COMx.
  *
  *  IMPORTANTE: este archivo es el main.c que genera STM32CubeIDE.
  *  Lo que TU escribes esta SIEMPRE entre "USER CODE BEGIN" y
  *  "USER CODE END". Si regeneras el codigo, esas partes no se borran.
  ******************************************************************************
  */
/* USER CODE END Header */
/* Includes ------------------------------------------------------------------*/
#include "main.h"

/* Private includes ----------------------------------------------------------*/
/* USER CODE BEGIN Includes */
#include <string.h>
/* USER CODE END Includes */

/* Private typedef -----------------------------------------------------------*/
/* USER CODE BEGIN PTD */

/* USER CODE END PTD */

/* Private define ------------------------------------------------------------*/
/* USER CODE BEGIN PD */
#define TAM_LINEA 100   /* una frase NMEA mide como maximo 82 letras */
/* USER CODE END PD */

/* Private macro -------------------------------------------------------------*/
/* USER CODE BEGIN PM */

/* USER CODE END PM */

/* Private variables ---------------------------------------------------------*/
COM_InitTypeDef BspCOMInit;
UART_HandleTypeDef huart6;

/* USER CODE BEGIN PV */
static uint8_t letra;                     /* la letra que acaba de llegar del GPS  */
static char    armando[TAM_LINEA];        /* la frase que estamos armando          */
static int     pos = 0;                   /* cuantas letras lleva 'armando'        */
static char    lista[TAM_LINEA];          /* una frase completa lista para enviar  */
static volatile int hay_frase = 0;        /* 1 = 'lista' tiene una frase nueva     */
/* USER CODE END PV */

/* Private function prototypes -----------------------------------------------*/
void SystemClock_Config(void);
static void MPU_Config(void);
static void MX_GPIO_Init(void);
static void MX_USART6_UART_Init(void);
/* USER CODE BEGIN PFP */
static int  EsFraseDePosicion(const char *frase);
static void EnviarAlPC(const char *texto);
/* USER CODE END PFP */

/* Private user code ---------------------------------------------------------*/
/* USER CODE BEGIN 0 */

/* USER CODE END 0 */

/**
  * @brief  The application entry point.
  * @retval int
  */
int main(void)
{

  /* USER CODE BEGIN 1 */

  /* USER CODE END 1 */

  /* MPU Configuration--------------------------------------------------------*/
  MPU_Config();

  /* MCU Configuration--------------------------------------------------------*/

  /* Reset of all peripherals, Initializes the Flash interface and the Systick. */
  HAL_Init();

  /* USER CODE BEGIN Init */

  /* USER CODE END Init */

  /* Configure the system clock */
  SystemClock_Config();

  /* USER CODE BEGIN SysInit */

  /* USER CODE END SysInit */

  /* Initialize all configured peripherals */
  MX_GPIO_Init();
  MX_USART6_UART_Init();
  /* USER CODE BEGIN 2 */

  /* USER CODE END 2 */

  /* Initialize leds */
  BSP_LED_Init(LED_GREEN);
  BSP_LED_Init(LED_YELLOW);
  BSP_LED_Init(LED_RED);

  /* Initialize COM1 port (115200, 8 bits (7-bit data + 1 stop bit), no parity */
  BspCOMInit.BaudRate   = 115200;
  BspCOMInit.WordLength = COM_WORDLENGTH_8B;
  BspCOMInit.StopBits   = COM_STOPBITS_1;
  BspCOMInit.Parity     = COM_PARITY_NONE;
  BspCOMInit.HwFlowCtl  = COM_HWCONTROL_NONE;
  if (BSP_COM_Init(COM1, &BspCOMInit) != BSP_ERROR_NONE)
  {
    Error_Handler();
  }

  /* Infinite loop */
  /* USER CODE BEGIN WHILE */
  EnviarAlPC("# Rastreador GPS listo. Esperando al GPS...\r\n");

  /* Le decimos al USART6: "avisame cuando llegue 1 letra" */
  HAL_UART_Receive_IT(&huart6, &letra, 1);

  uint32_t ultima_frase_ms = HAL_GetTick();

  while (1)
  {
    /* USER CODE END WHILE */

    /* USER CODE BEGIN 3 */
    if (hay_frase)
    {
      /* Solo mandamos las frases que traen la posicion */
      if (EsFraseDePosicion(lista))
      {
        EnviarAlPC(lista);
        EnviarAlPC("\r\n");
        BSP_LED_Toggle(LED_GREEN);          /* parpadea = llegan datos */

        /* En $GPRMC la letra despues de la 2a coma es A (valido) o V (sin senal) */
        if (strstr(lista, "RMC,") != NULL)
        {
          char *c = strchr(lista, ',');      /* 1a coma */
          if (c) c = strchr(c + 1, ',');     /* 2a coma */
          if (c && c[1] == 'A') BSP_LED_On(LED_YELLOW);   /* hay satelites */
          else                  BSP_LED_Off(LED_YELLOW);
        }
      }
      hay_frase = 0;                         /* ya la usamos: libre para la siguiente */
      ultima_frase_ms = HAL_GetTick();
      BSP_LED_Off(LED_RED);
    }

    /* Si pasan 3 segundos sin nada del GPS: LED rojo (revisa los cables) */
    if (HAL_GetTick() - ultima_frase_ms > 3000)
    {
      BSP_LED_On(LED_RED);
    }
  }
  /* USER CODE END 3 */
}

/**
  * @brief System Clock Configuration
  * @retval None
  */
void SystemClock_Config(void)
{
  RCC_OscInitTypeDef RCC_OscInitStruct = {0};
  RCC_ClkInitTypeDef RCC_ClkInitStruct = {0};

  /** Supply configuration update enable
  */
  HAL_PWREx_ConfigSupply(PWR_LDO_SUPPLY);

  /** Configure the main internal regulator output voltage
  */
  __HAL_PWR_VOLTAGESCALING_CONFIG(PWR_REGULATOR_VOLTAGE_SCALE2);

  while(!__HAL_PWR_GET_FLAG(PWR_FLAG_VOSRDY)) {}

  /** Initializes the RCC Oscillators according to the specified parameters
  * in the RCC_OscInitTypeDef structure.
  */
  RCC_OscInitStruct.OscillatorType = RCC_OSCILLATORTYPE_HSI;
  RCC_OscInitStruct.HSIState = RCC_HSI_DIV1;
  RCC_OscInitStruct.HSICalibrationValue = RCC_HSICALIBRATION_DEFAULT;
  RCC_OscInitStruct.PLL.PLLState = RCC_PLL_NONE;
  if (HAL_RCC_OscConfig(&RCC_OscInitStruct) != HAL_OK)
  {
    Error_Handler();
  }

  /** Initializes the CPU, AHB and APB buses clocks
  */
  RCC_ClkInitStruct.ClockType = RCC_CLOCKTYPE_HCLK|RCC_CLOCKTYPE_SYSCLK
                              |RCC_CLOCKTYPE_PCLK1|RCC_CLOCKTYPE_PCLK2
                              |RCC_CLOCKTYPE_D3PCLK1|RCC_CLOCKTYPE_D1PCLK1;
  RCC_ClkInitStruct.SYSCLKSource = RCC_SYSCLKSOURCE_HSI;
  RCC_ClkInitStruct.SYSCLKDivider = RCC_SYSCLK_DIV1;
  RCC_ClkInitStruct.AHBCLKDivider = RCC_HCLK_DIV1;
  RCC_ClkInitStruct.APB3CLKDivider = RCC_APB3_DIV1;
  RCC_ClkInitStruct.APB1CLKDivider = RCC_APB1_DIV1;
  RCC_ClkInitStruct.APB2CLKDivider = RCC_APB2_DIV1;
  RCC_ClkInitStruct.APB4CLKDivider = RCC_APB4_DIV1;

  if (HAL_RCC_ClockConfig(&RCC_ClkInitStruct, FLASH_LATENCY_1) != HAL_OK)
  {
    Error_Handler();
  }
}

/**
  * @brief USART6 Initialization Function  (GPS, 9600 baudios)
  * @param None
  * @retval None
  */
static void MX_USART6_UART_Init(void)
{

  /* USER CODE BEGIN USART6_Init 0 */

  /* USER CODE END USART6_Init 0 */

  /* USER CODE BEGIN USART6_Init 1 */

  /* USER CODE END USART6_Init 1 */
  huart6.Instance = USART6;
  huart6.Init.BaudRate = 9600;
  huart6.Init.WordLength = UART_WORDLENGTH_8B;
  huart6.Init.StopBits = UART_STOPBITS_1;
  huart6.Init.Parity = UART_PARITY_NONE;
  huart6.Init.Mode = UART_MODE_TX_RX;
  huart6.Init.HwFlowCtl = UART_HWCONTROL_NONE;
  huart6.Init.OverSampling = UART_OVERSAMPLING_16;
  huart6.Init.OneBitSampling = UART_ONE_BIT_SAMPLE_DISABLE;
  huart6.Init.ClockPrescaler = UART_PRESCALER_DIV1;
  huart6.AdvancedInit.AdvFeatureInit = UART_ADVFEATURE_NO_INIT;
  if (HAL_UART_Init(&huart6) != HAL_OK)
  {
    Error_Handler();
  }
  if (HAL_UARTEx_SetTxFifoThreshold(&huart6, UART_TXFIFO_THRESHOLD_1_8) != HAL_OK)
  {
    Error_Handler();
  }
  if (HAL_UARTEx_SetRxFifoThreshold(&huart6, UART_RXFIFO_THRESHOLD_1_8) != HAL_OK)
  {
    Error_Handler();
  }
  if (HAL_UARTEx_DisableFifoMode(&huart6) != HAL_OK)
  {
    Error_Handler();
  }
  /* USER CODE BEGIN USART6_Init 2 */

  /* USER CODE END USART6_Init 2 */

}

/**
  * @brief GPIO Initialization Function
  * @param None
  * @retval None
  */
static void MX_GPIO_Init(void)
{
  /* USER CODE BEGIN MX_GPIO_Init_1 */

  /* USER CODE END MX_GPIO_Init_1 */

  /* GPIO Ports Clock Enable */
  __HAL_RCC_GPIOG_CLK_ENABLE();
  __HAL_RCC_GPIOD_CLK_ENABLE();

  /* USER CODE BEGIN MX_GPIO_Init_2 */

  /* USER CODE END MX_GPIO_Init_2 */
}

/* USER CODE BEGIN 4 */

/*
 * Esta funcion la llama el HAL SOLITA cada vez que llega UNA letra del GPS
 * (es una interrupcion). Va juntando letras hasta el Enter ('\n').
 */
void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart)
{
  if (huart->Instance == USART6)
  {
    if (letra == '$')
    {
      pos = 0;                               /* empieza una frase nueva */
    }

    if (letra == '\n' || letra == '\r')
    {
      if (pos > 0 && !hay_frase)             /* frase terminada y el main ya uso la anterior */
      {
        armando[pos] = '\0';
        memcpy(lista, armando, pos + 1);
        hay_frase = 1;
      }
      pos = 0;
    }
    else if (pos < TAM_LINEA - 1)
    {
      armando[pos++] = (char)letra;
    }

    HAL_UART_Receive_IT(&huart6, &letra, 1); /* "avisame con la siguiente letra" */
  }
}

/* Si hay un error en el USART6 (por ejemplo se perdio una letra), volvemos a escuchar */
void HAL_UART_ErrorCallback(UART_HandleTypeDef *huart)
{
  if (huart->Instance == USART6)
  {
    pos = 0;
    HAL_UART_Receive_IT(&huart6, &letra, 1);
  }
}

/* 1 si la frase es $xxGGA o $xxRMC (la de la posicion). xx puede ser GP, GN, GL... */
static int EsFraseDePosicion(const char *frase)
{
  if (frase[0] != '$' || strlen(frase) < 7) return 0;
  return (strncmp(&frase[3], "GGA,", 4) == 0) || (strncmp(&frase[3], "RMC,", 4) == 0);
}

/* Manda texto al PC por el cable USB del ST-LINK (COM1 del BSP = USART3) */
static void EnviarAlPC(const char *texto)
{
  HAL_UART_Transmit(&hcom_uart[COM1], (uint8_t *)texto, strlen(texto), 100);
}

/* USER CODE END 4 */

 /* MPU Configuration */

void MPU_Config(void)
{
  MPU_Region_InitTypeDef MPU_InitStruct = {0};

  /* Disables the MPU */
  HAL_MPU_Disable();

  /** Initializes and configures the Region and the memory to be protected
  */
  MPU_InitStruct.Enable = MPU_REGION_ENABLE;
  MPU_InitStruct.Number = MPU_REGION_NUMBER0;
  MPU_InitStruct.BaseAddress = 0x0;
  MPU_InitStruct.Size = MPU_REGION_SIZE_4GB;
  MPU_InitStruct.SubRegionDisable = 0x87;
  MPU_InitStruct.TypeExtField = MPU_TEX_LEVEL0;
  MPU_InitStruct.AccessPermission = MPU_REGION_NO_ACCESS;
  MPU_InitStruct.DisableExec = MPU_INSTRUCTION_ACCESS_DISABLE;
  MPU_InitStruct.IsShareable = MPU_ACCESS_SHAREABLE;
  MPU_InitStruct.IsCacheable = MPU_ACCESS_NOT_CACHEABLE;
  MPU_InitStruct.IsBufferable = MPU_ACCESS_NOT_BUFFERABLE;

  HAL_MPU_ConfigRegion(&MPU_InitStruct);
  /* Enables the MPU */
  HAL_MPU_Enable(MPU_PRIVILEGED_DEFAULT);

}

/**
  * @brief  This function is executed in case of error occurrence.
  * @retval None
  */
void Error_Handler(void)
{
  /* USER CODE BEGIN Error_Handler_Debug */
  /* User can add his own implementation to report the HAL error return state */
  __disable_irq();
  while (1)
  {
  }
  /* USER CODE END Error_Handler_Debug */
}
#ifdef USE_FULL_ASSERT
/**
  * @brief  Reports the name of the source file and the source line number
  *         where the assert_param error has occurred.
  * @param  file: pointer to the source file name
  * @param  line: assert_param error line source number
  * @retval None
  */
void assert_failed(uint8_t *file, uint32_t line)
{
  /* USER CODE BEGIN 6 */
  /* User can add his own implementation to report the file name and line number,
     ex: printf("Wrong parameters value: file %s on line %d\r\n", file, line) */
  /* USER CODE END 6 */
}
#endif /* USE_FULL_ASSERT */
