pip install beautifulsoup4 requests


from bs4 import Beautifulsoup
import requests

url = "wtv url"

result = requests.get(url)
doc = Beautif
print(result.text)






url for page 1: https://www.hobbylobby.com/yarn-needle-art/yarn-tools/yarn/c/5-126-1001
url for page 2: https://www.hobbylobby.com/yarn-needle-art/yarn-tools/yarn/c/5-126-1001?page=2



something.json

results array holds a sub dictonary called facets i wonder what that is for it has sku brand color fiber theme on_sale category keywords isInStock yourPrice department productName subcategory availablity color-family yarn content just a shit ton of meta data is that benefical? 

results subarray hits is the gold mine
issues: some yarns do not have color variants 

important data 

"product.lowestOriginalPrice": 4.99,
"product.highestOriginalPrice": 4.99,
"product.lowestPrice": 3.49,
"product.highestPrice": 4.99,
"product.lowestDiscountedPrice": 3.49,
"product.highestDiscountedPrice": 3.49,
"objectID": "96097"

"activeVariantCount": 66,
"product.isNew": false,
"product.isInStock": true,

"picker": [
{
"color": "111 Hot Orchid",
"variantKey": "139108"
},
]
"productName": "I Love This Yarn",
"fiber": "100% Acrylic",
"yarn-weight": "4 - Medium",


weird key value 
"details": "
Content: 100% Acrylic
Color: GreenColor 
Code: 353 MentheYarn 
Weight:4 - MediumRecommended 
Knitting Needles:5mm (USA Size: 8 - UK Size: 6)
Knit Gauge:18 Stitches x 23 Rows = 4\" x 4\
"Recommended Crochet Hook:5.5mm (USA Size: I-9 - UK Size: 5)
Crochet Gauge:12 Single Crochet x 15 Rows = 4\" x 4\
"Skein Weight:7 Ounces
Skein Yardage:355 Yards
Quantity: 1
Care:
Machine Wash, Warm
Machine Dry
Do Not Iron
Do Not Bleach
Dry Cleanable, Any Solvent


 "color": "353 Menthe", only important becuase some yarns dont have variations so there wolnt be a picker array and I need the color name 

 "isNew": false,
 "sku": "331769" this is the sku of the display color on the thing

 discoveries: baby bee and yarn bee in general look to have many variants of yarn with yarns of one color like 
 Baby Bee Sweet Delight Pomp Yarn
 Baby Bee Sweet Delight Twist Yarn
 there are alot of variations of Baby Bee Sweet Delight which doesnt make any sense but oh well 
i have to come up with a parser for details key because it has alot of important information like care instructions yarn weight length gauge content etc 

question: which url do I need to create a link that takes me to that yarn product idc what color I just want to be able to go to hobby lobby and see the yarn

question: this data will be used in a google sheet to be a master list for quick retreival so I dont have to think to hard when adding yarn do you think i have all the keys i need

"variants_master"B2:B

idea: 
brand 
name
fiber
