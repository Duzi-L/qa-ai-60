def test_a(cfg):
    # 如果没报错，说明成功拿到了配置
    print("\n拿到的 base_url 是：", cfg["base_url"])
    
    # 断言 base_url 是否在 cfg 字典里
    assert "base_url" in cfg