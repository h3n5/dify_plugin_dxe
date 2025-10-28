## Dify Plugin DXE Tool


**Author:** [h3n5](https://github.com/h3n5)   
**Type:** tool  
**Github Repo:** [https://github.com/h3n5/dify-plugins](https://github.com/h3n5/dify-plugins)   
**Github Issues:** [issues](https://github.com/h3n5/dify-plugins/issues)   

---


### Description

Integrate the open platform capabilities of DanXiaoer

集成单小二开放平台能力

![Plugin](_assets/use.png)

![Authorization](_assets/auth.png)

You need to [download](https://danxiao2.oss-cn-hangzhou.aliyuncs.com/danxiaoer/Dify%E6%8F%92%E4%BB%B6.zip), and unzip it then install it

你需要 [下载](https://danxiao2.oss-cn-hangzhou.aliyuncs.com/danxiaoer/Dify%E6%8F%92%E4%BB%B6.zip) 后解压zip，然后安装

![Workflow](_assets/running.png)

---

### Input Format

Supports formats: [TEXT](#output-text-format), [JSON](#output-json-format)

Example:

```json
{
  "tmplId": "123",
  "fields": [
    {
        "name": "open_object_id",
        "value": ""
    },
    {
        "name": "custom_id",
        "value": "1878031"
    },
    {
        "name": "custom_name",
        "value": "test"
    },
    {
        "name": "custom_linkperson",
        "value": "test"
    },
    {
        "name": "address_type",
        "value": "1"
    },
    {
        "name": "address",
        "value": "文本"
    },
    {
        "name": "custom_detail_addr",
        "value": "test"
    },
    {
        "name": "prov_name",
        "value": ""
    },
    {
        "name": "city_name",
        "value": ""
    },
    {
        "name": "district_name",
        "value": ""
    },
    {
        "name": "street_name",
        "value": ""
    },
    {
        "name": "custom_longitude",
        "value": "100"
    },
    {
        "value": "20",
        "name": "custom_latitude"
    },
    {
        "name": "title",
        "value": "cesdify"
    },
    {
        "name": "custom_apply_time",
        "value": "2025-10-18 09:00"
    },
    {
        "name": "order_tags",
        "value": ""
    },
    {
        "name": "service_group",
        "value": ""
    },
    {
        "name": "co_571227",
        "value": "自定义"
    }
]
}
```


### FAQ

#### 1. How to Handle Errors When Installing Plugins? 安装插件时遇到异常应如何处理？

**Issue**: If you encounter the error message: plugin verification has been enabled, and the plugin you want to install has a bad signature, how to handle the issue?

**Solution**: Add the following line to the end of your .env configuration file: FORCE_VERIFYING_SIGNATURE=false
Once this field is added, the Dify platform will allow the installation of all plugins that are not listed (and thus not verified) in the Dify Marketplace.

**问题描述**：安装插件时遇到异常信息：plugin verification has been enabled, and the plugin you want to install has a bad signature，应该如何处理？

**解决办法**：在 .env 配置文件的末尾添加 FORCE_VERIFYING_SIGNATURE=false 字段即可解决该问题。
添加该字段后，Dify 平台将允许安装所有未在 Dify Marketplace 上架（审核）的插件，可能存在安全隐患。


#### 2. How to install the offline version 如何安装离线版本

Scripting tool for downloading Dify plugin package from Dify Marketplace and Github and repackaging [true] offline package (contains dependencies, no need to be connected to the Internet).

从Dify市场和Github下载Dify插件包并重新打【真】离线包（包含依赖，不需要再联网）的脚本工具。