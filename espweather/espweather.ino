#include <WiFi.h>
#include <HTTPClient.h>
#include <Arduino_JSON.h>
#include "time.h"

// RGB LED pins - adjust these to match your wiring
#define RED_PIN    27  // GPIO pin for red
#define GREEN_PIN  26  // GPIO pin for green
#define BLUE_PIN   25  // GPIO pin for blue

// WiFi credentials
const char* ssid = "6853";
const char* password = "12345678";

// Store hourly temperatures
#define HOURS_IN_DAY 24
float hourlyTemps[HOURS_IN_DAY];
int lastFetchDay = -1;  // To track when we last fetched data

// NTP Server settings
const char* ntpServer = "pool.ntp.org";
const long gmtOffset_sec = 28800;  // GMT+8 for Singapore
const int daylightOffset_sec = 0;

// OpenMeteo API endpoint
const char* openMeteoUrl = "https://api.open-meteo.com/v1/forecast?latitude=22.2006&longitude=113.5461&hourly=temperature_2m&timezone=Asia%2FSingapore";

void setup() {
  Serial.begin(115200);

  // Setup LED pins as analog outputs
  pinMode(RED_PIN, OUTPUT);
  pinMode(GREEN_PIN, OUTPUT);
  pinMode(BLUE_PIN, OUTPUT);
  
  // Initialize all LEDs to OFF
  analogWrite(RED_PIN, 0);
  analogWrite(GREEN_PIN, 0);
  analogWrite(BLUE_PIN, 0);

  // Connect to WiFi
  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("");
  Serial.println("WiFi connected");

  // Init and get the time
  configTime(gmtOffset_sec, daylightOffset_sec, ntpServer);

  // Get initial weather data
  delay(1000);  // Wait a bit for time sync
  
  struct tm timeinfo;
  fetchDailyForecast();
  if (getLocalTime(&timeinfo)) {
    lastFetchDay = timeinfo.tm_mday;  // Mark today as fetched
  }
}

void loop() {
  struct tm timeinfo;
  if(!getLocalTime(&timeinfo)){
    Serial.println("Failed to obtain time");
    delay(10000);
    return;
  }

  // Print current time
  printLocalTime();
  
  // Fetch new data at 8 AM if we haven't already done it today
  if(timeinfo.tm_hour == 8 && timeinfo.tm_mday != lastFetchDay) {
    fetchDailyForecast();
    lastFetchDay = timeinfo.tm_mday;
  }
  
  // Display current temperature and update LED color
  if(lastFetchDay != -1) {
    float currentTemp = hourlyTemps[timeinfo.tm_hour];
    Serial.print("Temperature: ");
    Serial.print(currentTemp);
    Serial.println("°C");
    
    // Update LED color based on temperature
    updateLEDColor(currentTemp);
  }
  
  // Wait for 1 minute before next update
  delay(60000);
}

void printLocalTime() {
  struct tm timeinfo;
  if(!getLocalTime(&timeinfo)){
    Serial.println("Failed to obtain time");
    return;
  }
  Serial.println(&timeinfo, "%A, %B %d %Y %H:%M:%S");
}

void fetchDailyForecast() {
  if(WiFi.status() == WL_CONNECTED) {
    Serial.println("Fetching weather forecast for today...");
    HTTPClient http;
    
    http.begin(openMeteoUrl);
    int httpResponseCode = http.GET();
    
    if (httpResponseCode > 0) {
      String payload = http.getString();
      JSONVar myObject = JSON.parse(payload);
      
      if (JSON.typeof(myObject) == "undefined") {
        Serial.println("Parsing input failed!");
        return;
      }
      
      JSONVar hourly = myObject["hourly"];
      JSONVar temperatures = hourly["temperature_2m"];
      JSONVar timeArray = hourly["time"];
      
      // Get current time to find today's starting index
      struct tm timeinfo;
      if(!getLocalTime(&timeinfo)) {
        Serial.println("Failed to obtain time");
        return;
      }
      
      // Find today's starting index
      char todayStr[25];
      strftime(todayStr, sizeof(todayStr), "%Y-%m-%d", &timeinfo);
      int startIndex = -1;
      
      for(int i = 0; i < timeArray.length(); i++) {
        const char* timeStr = (const char*)timeArray[i];
        if(strstr(timeStr, todayStr) != NULL) {
          startIndex = i;
          break;
        }
      }
      
      if(startIndex != -1) {
        // Store temperatures for each hour of today
        Serial.println("Today's hourly forecast:");
        for(int i = 0; i < HOURS_IN_DAY && (startIndex + i) < timeArray.length(); i++) {
          hourlyTemps[i] = double(temperatures[startIndex + i]);
          Serial.print(i);
          Serial.print(":00 - ");
          Serial.print(hourlyTemps[i]);
          Serial.println("°C");
        }
        Serial.println("Forecast stored successfully!");
      }
    }
    else {
      Serial.print("Error code: ");
      Serial.println(httpResponseCode);
    }
    http.end();
  }
}

void updateLEDColor(float temperature) {
  // First turn off all LEDs
  analogWrite(RED_PIN, 0);
  analogWrite(GREEN_PIN, 0);
  analogWrite(BLUE_PIN, 0);
  
  if (temperature <= 0) {
    // Pale blue for temperatures under 0°C
    analogWrite(BLUE_PIN, 255);
    analogWrite(RED_PIN, 180);
    analogWrite(GREEN_PIN, 180);
    Serial.println("LED Color: Pale Blue (Under 0°C)");
  }
  else if (temperature <= 10) {
    // Blue for 0-10°C
    analogWrite(BLUE_PIN, 255);
    Serial.println("LED Color: Blue (0-10°C)");
  }
  else if (temperature <= 20) {
    // Green for 10-20°C
    analogWrite(GREEN_PIN, 255);
    Serial.println("LED Color: Green (10-20°C)");
  }
  else if (temperature <= 25) {
    // Yellow for 20-25°C
    analogWrite(RED_PIN, 255);
    analogWrite(GREEN_PIN, 255);
    Serial.println("LED Color: Yellow (20-25°C)");
  }
  else if (temperature <= 30) {
    // Orange for 25-30°C
    analogWrite(RED_PIN, 255);
    analogWrite(GREEN_PIN, 165);
    Serial.println("LED Color: Orange (25-30°C)");
  }
  else {
    // Red for temperatures above 30°C
    analogWrite(RED_PIN, 255);
    Serial.println("LED Color: Red (Above 30°C)");
  }
}
