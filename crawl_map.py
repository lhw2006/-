import json
import os
import time

import copyheaders
import pandas
import pymongo
import requests
from lxml import etree

headers = copyheaders.headers_raw_to_dict(b"""
accept:text/javascript, text/html, application/xml, text/xml, */*
accept-language:zh-CN,zh;q=0.9
connection:keep-alive
cookie:timezoneOffset=28800,0; sessionid=fdaeb44dc3796914ddca062a; steamCountry=TW%7Ce762a8c893b08c9aaaffbbea1454f590; recentlyVisitedAppHubs=2358720; steamLoginSecure=76561199685178316%7C%7CeyAidHlwIjogIkpXVCIsICJhbGciOiAiRWREU0EiIH0.eyAiaXNzIjogInI6MDAxM18yNUZCQTM2MV83QkUzMCIsICJzdWIiOiAiNzY1NjExOTk2ODUxNzgzMTYiLCAiYXVkIjogWyAid2ViOmNvbW11bml0eSIgXSwgImV4cCI6IDE3NDIxMzgzMTMsICJuYmYiOiAxNzMzNDExNTgyLCAiaWF0IjogMTc0MjA1MTU4MiwgImp0aSI6ICIwMDBFXzI1RkJBMjIwXzdCMTM5IiwgIm9hdCI6IDE3NDIwNTE1ODIsICJydF9leHAiOiAxNzYwMTg4MDI4LCAicGVyIjogMCwgImlwX3N1YmplY3QiOiAiMTg1LjIyMC4yMzYuMjgiLCAiaXBfY29uZmlybWVyIjogIjE4NS4yMjAuMjM2LjI4IiB9.K7KYkZvmUCtY7TwdUmhDR26mZa5dMPacKZElwXTCezaBr7xE2Mmv1Da0bSQN89KhjS368ctT42EgdI8qEu5eAw; browserid=255121578640475677; app_impressions=2358720@2_9_100010_|2358720@2_9_100010_|2358720@2_9_100010_|2358720@2_9_100010_|2358720@2_9_100010_|2358720@2_9_100010_|2358720@2_9_100010_|2358720@2_9_100010_|2358720@2_9_100010_|2358720@2_9_100010_|2358720@2_9_100010_|2358720@2_9_100010_|2358720@2_9_100010_|2358720@2_9_100010_|2358720@2_9_100010_|2358720@2_9_100010_|2358720@2_9_100010_|2358720@2_9_100010_|2358720@2_9_100010_|2358720@2_9_100010_|2358720@2_9_100010_|2358720@2_9_100010_
host:steamcommunity.com
referer:https://steamcommunity.com/app/1091500/reviews/?browsefilter=toprated&snr=1_5_100010_&filterLanguage=english
sec-ch-ua:"Chromium";v="134", "Not:A-Brand";v="24", "Google Chrome";v="134"
sec-ch-ua-mobile:?0
sec-ch-ua-platform:"Windows"
sec-fetch-dest:empty
sec-fetch-mode:cors
sec-fetch-site:same-origin
user-agent:Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36
x-prototype-version:1.7
x-requested-with:XMLHttpRequest
""")


def send_get(url,headers,params):
    while 1:
        try:
            response = requests.get(
                url,
                headers=headers,
                params=params,
                timeout=(10,10)
            )
            return response
        except Exception as e:
            print(f'some error:{e}')
            time.sleep(1)

def start_crawl():
    pagecofig  = {
        "p":'AoIFP+vVMEAAAABy2cbJBA==',
    }
    for page in range(2242,4000):
        url = "https://steamcommunity.com/app/1091500/homecontent/"
        params = {
            "userreviewscursor": pagecofig["p"],
            "userreviewsoffset":  (page-1)*10,
            "p": page,
            "workshopitemspage": page,
            "readytouseitemspage": page,
            "mtxitemspage": page,
            "itemspage": page,
            "screenshotspage": page,
            "videospage": page,
            "artpage": page,
            "allguidepage": page,
            "webguidepage": page,
            "integratedguidepage": page,
            "discussionspage": page,
            "numperpage": "10",
            "browsefilter": "toprated",
            "appHubSubSection": "16",
            "l": "schinese",
            "filterLanguage": "default",
            "searchText": "",
            "maxInappropriateScore": "100",
            "forceanon": "1"
        }

        response = send_get(url,headers,params).text
        document = etree.HTML(response)

        try:
            all_comments = document.xpath(".//div[@class='apphub_Card modalContentLink interactable']")
        except:
            all_comments = []

        print(page,len(all_comments))
        if len(all_comments) == 0:
            continue

        for comment in all_comments:
            saveitem = {}
            saveitem["_id"] = "".join(comment.xpath("./@data-modal-content-url"))
            saveitem["有价值数"] = " ".join([ i.strip() for i in comment.xpath(".//div[@class='found_helpful']/text()") if i.strip() != ''][:1])
            saveitem["欢乐数"] = " ".join([ i.strip() for i in comment.xpath(".//div[@class='found_helpful']/text()") if i.strip() != ''][1:2])
            saveitem["勋章数"] = "".join(comment.xpath(".//div[@class='review_award_aggregated tooltip']//text()")).strip()
            saveitem['是否推荐'] = "".join(comment.xpath(".//div[@class='reviewInfo']/div[@class='title']//text()")).strip()
            saveitem['总时长'] = "".join(comment.xpath(".//div[@class='reviewInfo']/div[@class='hours']//text()")).strip()
            saveitem['发布于'] = "".join(comment.xpath(".//div[@class='apphub_CardTextContent']/div[@class='date_posted']/text()")).strip()
            saveitem['评论内容'] = "".join(comment.xpath(".//div[@class='apphub_CardTextContent']/text()")).strip()
            saveitem['评论数'] = "".join(comment.xpath(".//div[@class='apphub_CardCommentCount alignNews']/text()")).strip()
            saveitem['评论内容'] = "".join(comment.xpath(".//div[@class='apphub_CardTextContent']/text()")).strip()
            saveitem["作者名称"] = "".join(comment.xpath(".//div[@class='apphub_friend_block']/div[contains(@class,'apphub_CardContentAuthorName')]/a[last()]/text()")[:1])
            saveitem["作者链接"] = "".join(comment.xpath(".//div[@class='apphub_friend_block']/div[contains(@class,'apphub_CardContentAuthorName')]/a[last()]/@href")[:1])
            saveitem["作者拥有游戏数"] = "".join(comment.xpath(".//div[@class='apphub_friend_block']/div[contains(@class,'apphub_CardContentMoreLink')]/text()")[:1])

            print(page,saveitem)

            with open("./comment.txt",'a',encoding='utf-8') as f:
                f.write(json.dumps(saveitem,ensure_ascii=False))
                f.write('\n')

            # try:
            #     pycur.insert_one(saveitem)
            # except Exception as e:
            #     print(f'insert error:{e}')

        if len(all_comments) <= 0:
            break

        else:
            userreviewscursor = "".join(document.xpath(".//input[@name='userreviewscursor']/@value"))
            pagecofig["p"] = userreviewscursor

            print(f">>> 下一页：{userreviewscursor}")



if  __name__ == '__main__':


    os.environ["http_proxy"] = "http://127.0.0.1:7890"
    os.environ["https_proxy"] = "http://127.0.0.1:7890"

    # start_crawl()

    with open("./comment.txt",'r',encoding='utf-8') as f:
        all_blogs = [json.loads(i.strip()) for i in f.readlines()]

    df = pandas.DataFrame(all_blogs)

    with pandas.ExcelWriter('评论表.xlsx', engine='xlsxwriter', options={'strings_to_urls': False}) as writer:
        df.to_excel(writer, index=False)
