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
cookie:timezoneOffset=28800,0; wants_mature_content_apps=1091500; recentlyVisitedAppHubs=1091500; sessionid=62b947d87ee1de952d3d087f; steamCountry=IN%7Cd3f8332c485539de35a587e208ea147e; rgTopicView_General_35210272_5=%7B%22599659270907279072%22%3A1762712403%2C%22664970992295086526%22%3A1762712755%7D; app_impressions=1091500@2_9_100011_|1091500@2_9_100011_|1091500@2_9_100011_|1091500@2_9_100006_|1091500@2_9_100006_100202|1091500@2_9_100006_100202|1091500@2_9_100006_100202|1091500@2_9_100006_100202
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
            time.sleep(1)
            return response
        except Exception as e:
            print(f'some error:{e}')
            time.sleep(1)

def start_crawl():

    for page in range(1,20):
        url = "https://steamcommunity.com/forum/35210272/General/render/5/"
        params = {
            "start": (page-1)*15,
            "count": "15"
        }

        response = send_get(url,headers,params).json()
        topics_html = response.get("topics_html",'-')
        document = etree.HTML(topics_html)

        all_posts = document.xpath(".//div[@class='forum_topic  unread']")

        print(page,len(all_posts))

        for comment in all_posts:
            saveitem = {}

            saveitem["帖子id"] = "".join(comment.xpath("./@data-gidforumtopic"))
            saveitem["帖子链接"] = "".join(comment.xpath("./a[1]/@href"))
            saveitem["评论数量"] = "".join(comment.xpath(".//div[@class='forum_topic_reply_count']/text()")).strip()
            saveitem["最新回复时间"] = "".join(comment.xpath(".//div[@class='forum_topic_lastpost']/@title")).strip()


            detail_response = send_get(saveitem["帖子链接"],headers,{}).text
            detail_docuent = etree.HTML(detail_response)

            saveitem["发帖人链接"] = "".join(detail_docuent.xpath(".//div[@class='authorline']/a/@href")).strip()
            saveitem["发帖人名称"] = "".join(detail_docuent.xpath(".//div[@class='authorline']/a//text()")).strip()
            saveitem["发帖人时间"] = "".join(detail_docuent.xpath(".//div[@class='authorline']/span[@class='date']/@title")).strip()

            saveitem["发帖标题"] = "".join(detail_docuent.xpath(".//div[@class='forum_op']/div[contains(@class,'topic')]//text()")).strip()
            saveitem["发帖内容"] = "".join(detail_docuent.xpath(".//div[@class='forum_op']/div[contains(@class,'content')]//text()")).strip()



            print(page,f'帖子：',saveitem)

            with open("./post.txt",'a',encoding='utf-8') as f:
                f.write(json.dumps(saveitem,ensure_ascii=False))
                f.write('\n')


            all_comments = detail_docuent.xpath(".//div[contains(@class,'commentthread_comment responsive_body_text')]")

            print(f">>> 发现评论数：{len(all_comments)}")

            for comment in all_comments:

                comment_dict = {}
                comment_dict["帖子id"] = saveitem["帖子id"]
                comment_dict["评论id"] = "".join(comment.xpath("./@id"))
                comment_dict["评论人名称"] = "".join(comment.xpath(".//div[@class='commentthread_comment_author']/a//text()")).strip()
                comment_dict["评论人链接"] = "".join(comment.xpath(".//div[@class='commentthread_comment_author']/a/@href")).strip()
                comment_dict["评论时间"] = "".join(comment.xpath(".//div[@class='commentthread_comment_author']//span[@class='commentthread_comment_timestamp']/@title")).strip()
                comment_dict["评论内容"] = "".join(comment.xpath(".//div[@class='commentthread_comment_text']//text()")).strip()
                print(page,f'评论：',1,comment_dict)
                with open("./comment.txt",'a',encoding='utf-8') as f:
                    f.write(json.dumps(comment_dict,ensure_ascii=False))
                    f.write('\n')
            if int(saveitem["评论数量"]) > 15:


                for comment_page in range(2,int(saveitem["评论数量"]) // 15 + 2):

                    comment_sub_query = f'{saveitem["帖子链接"]}?ctp={comment_page}'

                    comment_sub_response = send_get(comment_sub_query,headers,{}).text

                    comment_sub_docuent = etree.HTML(comment_sub_response)
                    all_sub_comments = comment_sub_docuent.xpath(".//div[contains(@class,'commentthread_comment responsive_body_text')]")

                    print(f">>> 发现评论数：{len(all_sub_comments)}")

                    for comment in all_sub_comments:
                        comment_dict = {}
                        comment_dict["帖子id"] = saveitem["帖子id"]
                        comment_dict["评论id"] = "".join(comment.xpath("./@id"))
                        comment_dict["评论人名称"] = "".join(comment.xpath(".//div[@class='commentthread_comment_author']/a//text()")).strip()
                        comment_dict["评论人链接"] = "".join(comment.xpath(".//div[@class='commentthread_comment_author']/a/@href")).strip()
                        comment_dict["评论时间"] = "".join(comment.xpath(".//div[@class='commentthread_comment_author']//span[@class='commentthread_comment_timestamp']/@title")).strip()
                        comment_dict["评论内容"] = "".join(comment.xpath(".//div[@class='commentthread_comment_text']//text()")).strip()
                        print(page, f'评论：',comment_page, comment_dict)
                        with open("./comment.txt",'a',encoding='utf-8') as f:
                            f.write(json.dumps(comment_dict,ensure_ascii=False))
                            f.write('\n')


        if len(all_posts) <= 0:
            break




if  __name__ == '__main__':


    os.environ["http_proxy"] = "http://127.0.0.1:7890"
    os.environ["https_proxy"] = "http://127.0.0.1:7890"

    start_crawl()


    with open("./comment.txt",'r',encoding='utf-8') as f:
        all_blogs = [json.loads(i.strip()) for i in f.readlines()]

    df = pandas.DataFrame(all_blogs)

    with pandas.ExcelWriter('评论表.xlsx', engine='xlsxwriter', options={'strings_to_urls': False}) as writer:
        df.to_excel(writer, index=False)

    with open("./post.txt",'r',encoding='utf-8') as f:
        all_blogs = [json.loads(i.strip()) for i in f.readlines()]

    df = pandas.DataFrame(all_blogs)

    with pandas.ExcelWriter('帖子表.xlsx', engine='xlsxwriter', options={'strings_to_urls': False}) as writer:
        df.to_excel(writer, index=False)


