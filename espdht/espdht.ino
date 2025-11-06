#include <DHT.h>

// Define DHT sensor pin and type
#define DHTPIN 4        // Pin connected to DHT sensor
#define DHTTYPE DHT11   // DHT 11 (change to DHT22 if using DHT22)

// Initialize DHT sensor
DHT dht(DHTPIN, DHTTYPE);

void setup() {
  // Initialize serial communication
  Serial.begin(115200);
  Serial.println("DHT Sensor Test");
  
  // Initialize DHT sensor
  dht.begin();
  
  Serial.println("DHT sensor initialized at pin 4");
  delay(2000); // Wait for sensor to stabilize
}

void loop() {
  // Wait a few seconds between measurements
  delay(2000);
  
  // Read humidity
  float humidity = dht.readHumidity();
  
  // Read temperature as Celsius
  float temperature = dht.readTemperature();
  
  // Read temperature as Fahrenheit
  float temperatureF = dht.readTemperature(true);
  
  // Check if any reads failed
  if (isnan(humidity) || isnan(temperature) || isnan(temperatureF)) {
    Serial.println("Failed to read from DHT sensor!");
    return;
  }
  
  // Compute heat index in Celsius
  float heatIndexC = dht.computeHeatIndex(temperature, humidity, false);
  
  // Compute heat index in Fahrenheit
  float heatIndexF = dht.computeHeatIndex(temperatureF, humidity);
  
  // Display results
  Serial.println("----------------------------");
  Serial.print("Humidity: ");
  Serial.print(humidity);
  Serial.println(" %");
  
  Serial.print("Temperature: ");
  Serial.print(temperature);
  Serial.print(" °C / ");
  Serial.print(temperatureF);
  Serial.println(" °F");
  
  Serial.print("Heat Index: ");
  Serial.print(heatIndexC);
  Serial.print(" °C / ");
  Serial.print(heatIndexF);
  Serial.println(" °F");
  Serial.println("----------------------------");
}
