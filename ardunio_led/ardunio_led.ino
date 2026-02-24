#include <cvzone.h>

SerialData serialData(2,1);
int valsRec[1];

int green_pin_down = 10;
int red_pin_down = 9;
int green_pin_up = 7;
int red_pin_up = 6;

void setup() {
  serialData.begin(9600);
  pinMode(green_pin_down, OUTPUT);
  pinMode(red_pin_down, OUTPUT);
  pinMode(green_pin_up, OUTPUT);
  pinMode(red_pin_up, OUTPUT);
}

void loop() {

  serialData.Get(valsRec);

  if (valsRec[0] == 0){
    digitalWrite(red_pin_down, 1);
    digitalWrite(red_pin_up, 1);

    digitalWrite(green_pin_up, 0);
    digitalWrite(green_pin_down, 0);

  } else if (valsRec[0] == 1)
  {
    digitalWrite(green_pin_down, 1);
    digitalWrite(red_pin_up, 1);

    digitalWrite(green_pin_up, 0);
    digitalWrite(red_pin_down, 0);

  }else if (valsRec[0] == 2)
  {
    digitalWrite(green_pin_up, 1);
    digitalWrite(red_pin_down, 1);

    digitalWrite(red_pin_up, 0);
    digitalWrite(green_pin_down, 0);
  }

}
