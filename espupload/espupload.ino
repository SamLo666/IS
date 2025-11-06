#include <WiFi.h>
#include <HTTPClient.h>
#include <time.h>
#include <DHT.h>

#define DHTPIN 4
#define DHTTYPE DHT11  // Change to DHT11 if using DHT11

DHT dht(DHTPIN, DHTTYPE);

const char* ssid = "6853";
const char* pass = "12345678";
const char* GAS_URL = "https://script.google.com/macros/s/AKfycbwlhAEeiFxZhNDkHK9Ar_mz-yLsdd32k86WtvIdI7lTjSmKD9CJcgaUZVPwTERrJD3N4A/exec"; // 你的 /exec 連結

unsigned long previousMillis = 0;
const unsigned long interval = 5000; // 5 seconds

void setup() {
    Serial.begin(115200);
    
    // Initialize DHT sensor
    dht.begin();
    Serial.println("DHT sensor initialized");
    
    WiFi.begin(ssid, pass);
    while (WiFi.status() != WL_CONNECTED) { delay(300); Serial.print('.');}
    Serial.println("\nConnected to WiFi");
    
    // Configure time
    configTime(8 * 3600, 0, "pool.ntp.org", "time.nist.gov");
    Serial.println("Waiting for time sync...");
    while (time(nullptr) < 100000) {
        delay(100);
    }
    Serial.println("Time synced");
}


void loop() {
    unsigned long currentMillis = millis();
    
    if (currentMillis - previousMillis >= interval) {
        previousMillis = currentMillis;
        
        // Read DHT sensor
        float temperature = dht.readTemperature();
        float humidity = dht.readHumidity();
        
        // Check if readings are valid
        if (isnan(temperature) || isnan(humidity)) {
            Serial.println("Failed to read from DHT sensor!");
            return;
        }
        
        Serial.print("Temperature: ");
        Serial.print(temperature);
        Serial.print("°C, Humidity: ");
        Serial.print(humidity);
        Serial.println("%");
        
        // Get current date in dd/mm/yyyy format
        time_t now = time(nullptr);
        struct tm* timeinfo = localtime(&now);
        char dateStr[11];
        sprintf(dateStr, "%02d/%02d/%04d", timeinfo->tm_mday, timeinfo->tm_mon + 1, timeinfo->tm_year + 1900);
        
        HTTPClient http;
        http.begin(GAS_URL);
        http.addHeader("Content-Type", "application/json");


        String payload = String("{\"device\":\"ESP32_A1\",\"value\":") + String(temperature, 1) + ",\"extra\":\"" + String(humidity, 1) + "\"}";
        int code = http.POST(payload);
        Serial.printf("HTTP %d\n", code);
        Serial.print("Payload sent: ");
        Serial.println(payload);
        Serial.println(http.getString());
        http.end();
    }
}