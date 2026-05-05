import json 
from  request  import *
from lxml import html
import re
from db import create_database, create_table, insert_product

url ="https://www.lenskart.com/lenskart-lk-e18934-sky-blue-eyeglasses.html"

def json_extract(url):
    data = request(url)

    # with open("product.html",'w',encoding='utf-8') as f:
        # f.write(data)



    tree = html.fromstring(data)
    data = tree.xpath("//script[@type = 'application/json']/text()")[0]
    # print(data)

    script = json.loads(data)
    return script

# with open("product.json",'w',encoding='utf-8') as f:
#     json.dump(script,f,indent=4,ensure_ascii=False)


features = []
specifications = []
def paresr():
    script=json_extract(url)
    all_data = script.get('props').get('pageProps').get('data').get('productDetailData').get('result')
    for a in all_data:
        if a.get('id') == 'gallery':
            name=a.get('data').get('title')
            model_name=a.get('data').get('modelName')
            brand_name=a.get('data').get('brandName')
            prices=a.get('data').get('prices')
            speci = a.get('data').get('specifications',[])
            img_data = a.get('data', {}).get('galleryWidget', {}).get('data', [])
            
            images=[]
            videos=[]

            for i in img_data:
                if i.get("type") == "IMAGE":
                    if i.get("imageUrl"):
                        images.append(i.get("imageUrl"))

                elif i.get("type") == "VIDEO":
                    if i.get("videoUrl"):
                        videos.append(i.get("videoUrl"))
            
            for s in speci:
                section_name = s.get('name')   # e.g. "General", "Frame", etc.
                items = s.get('items', [])

                section_block = {
                    "name": section_name,
                    "items": []
                }

                for i in items:
                    s_name = i.get('name')
                    s_value = i.get('value')

                    section_block["items"].append({
                        "key": s_name,
                        "value": s_value
                    })

                specifications.append(section_block)

            reviews_data = a.get('data', {}).get('review', {}).get('reviews',[])

            reviews = {}

            for r in reviews_data:
                stars = r.get("noOfStars")

                if stars not in reviews:
                    reviews[stars] = []

                reviews[stars].append({
                    "reviewer": r.get("reviewee"),
                    "title": r.get("reviewTitle"),
                    "comment": r.get("reviewDetail"),
                    "date": r.get("reviewDate")
                })
        
        if a.get('id') == 'feature':
            high_data = a.get('data', [])

            section_block = {
                "name": "feature",
                "items": []
            }

            for h in high_data:
                label = h.get('label')
                img = h.get('imageUrl')

                section_block["items"].append({
                    "key": label,
                    "value": img
                })

            features.append(section_block)
    product_id = script.get('props').get('pageProps').get('data').get('id')
    # print(product_id)      
    s_product_api =f'https://api-gateway.juno.lenskart.com/v2/products/{product_id}/similar-products'
    params = {
        'page': '0',
        'page-size': '30',
        'layout': '1',
        }
    similar_products = request(s_product_api,params)
    if similar_products:
        similar_products = json.loads(similar_products)
        similar_p = [{'product_id':p.get('id'),'img':p.get('image_url'),'prices':[{'name':i.get('name'),'price':i.get('price')} for i in p.get('prices')]} for p in similar_products.get('result').get('product_list')]

    pincode=380001
    lat_log = get_lat_log(pincode)

    if lat_log:
        try:
            match = re.search(r'\{[\s\S]*\}', lat_log)
            if match:
                lat_data = json.loads(match.group(0))
                for l in lat_data.get('results', []):
                    loc = l.get('geometry', {}).get('location', {})
                    lat = loc.get('lat')
                    lng = loc.get('lng')
                
        except Exception as e:
            print(f'error-{e}')
        

    if lat and lng and product_id:
        try:
            store_api = f'https://api-gateway.juno.lenskart.com/v2/products/product/{product_id}/nearbyStoreInventory'
            params = {'lat': lat, 'lon': lng}
            store_data = request(store_api, params)

            if store_data:
                json_store_data = json.loads(store_data)
                stores = [{
                    'code': s.get('code'),
                    'name': s.get('name'),
                    'open_time': s.get('openingTime'),
                    'close_time': s.get('closingTime'),
                    'phone_number': s.get('telephone'),
                    'url': s.get('url'),
                    'store_distance': s.get('storeDistance')
                } for s in json_store_data.get('result', {}).get('storeList', [])] or None
        except Exception as e:
            print(f'Error-{e}')
    delivery_api = 'https://api-gateway.juno.lenskart.com/v1/shipping/tat'
    params = {
        'pincode': pincode,
        'productId': product_id,
    }
    avaliblity_check = request(delivery_api,params)

    if avaliblity_check:
        avalible_json_data = json.loads(avaliblity_check)
        with open('1.json','w',encoding='utf-8') as f:
            json.dump(avalible_json_data,f,indent=4,default=str)
        for r in avalible_json_data.get('result'):
            promis = {'promis':r.get('promiseTypeLabel'),'image':r.get('imageUrl'),'benifits':[b.get('label') for b in r.get('benefits')]}            
# -------------------------------
# Final Output
# -------------------------------
    output = {
        'productId': product_id,
        'name': name,
        'modelname': model_name,
        'brandname': brand_name,
        'prices': prices,
        'specifictions': specifications,
        'features': features,
        'images':images,
        'videos':videos, 
        'review':reviews,
        'stores':stores,
        'similar_products':similar_p,
        'delivery':promis
    }
    insert_product(output)

    with open('output.json','w',encoding='utf-8') as f:
        json.dump(output,f,indent=4,ensure_ascii=False)

create_database()
create_table()
paresr()    