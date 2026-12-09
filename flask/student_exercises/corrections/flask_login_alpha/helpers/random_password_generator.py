import string
import random

def generate_password(
    uppercase: bool, 
    lowercase: bool, 
    digits: bool, 
    specials_char: bool, 
    length: int
) -> str:
  if length < 4:
    return "Error: Password should be at least 4 characters"

  pwd: str = ""
  population: str = ""

  if uppercase:
    pwd += random.choice(string.ascii_uppercase)
    population += string.ascii_uppercase
  
  if lowercase:
    pwd += random.choice(string.ascii_lowercase)
    population += string.ascii_lowercase
  
  if digits:
    pwd += random.choice(string.digits)
    population += string.digits
  
  if specials_char:
    pwd += random.choice(string.punctuation)
    population += string.punctuation

  if pwd == "":
    return "Error: Please select at least one population"

  remaining_chars: list[str] = random.choices(population, k=length-len(pwd))
  pwd_l: list[str] = list(pwd) + remaining_chars
  random.shuffle(pwd_l)

  return "".join(pwd_l)
  

if __name__ == '__main__':
  print(generate_password(True, False, True, False, 8))