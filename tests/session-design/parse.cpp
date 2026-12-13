#include <hyprlang.hpp>

#include <filesystem>
#include <initializer_list>
#include <iostream>
#include <set>
#include <string>
#include <string_view>

using namespace Hyprlang;

void fields(CConfig& cfg, const char* category, std::initializer_list<const char*> strings,
            std::initializer_list<const char*> integers) {
    for (const char* key : strings)
        cfg.addSpecialConfigValue(category, key, STRING{""});
    for (const char* key : integers)
        cfg.addSpecialConfigValue(category, key, INT{0});
}

int main(int argc, char** argv) {
    if (argc != 3)
        return 2;
    const std::string_view component(argv[1]);
    const bool plane = component == "paper-plane";
    const bool paper = plane || component == "paper";
    CConfig config(argv[2], {.throwAllErrors = true});
    if (paper) {
        config.addConfigValue("ipc", INT{1});
        config.addConfigValue("splash", INT{0});
        config.addSpecialCategory("wallpaper", {.key = "monitor"});
        fields(config, "wallpaper", {"monitor", "path", "fit_mode"}, {});
    } else {
        config.addConfigValue("general:hide_cursor", INT{1});
        for (const char* category : {"background", "label", "shape", "input-field"})
            config.addSpecialCategory(category, {.anonymousKeyBased = true});
        fields(config, "background", {"monitor", "path"}, {"color", "blur_passes"});
        fields(config, "label", {"monitor", "text", "font_family", "position", "halign", "valign"},
               {"font_size", "color", "zindex"});
        fields(config, "shape", {"monitor", "size", "border_color", "position", "halign", "valign"},
               {"color", "border_size", "rounding", "zindex"});
        fields(config, "input-field",
               {"monitor", "size", "position", "halign", "valign", "outer_color", "check_color",
                "fail_color", "font_family", "placeholder_text", "check_text", "fail_text"},
               {"rounding", "outline_thickness", "inner_color", "font_color", "fade_on_empty", "zindex"});
    }
    config.commence();
    const auto result = config.parse();
    if (result.error) {
        std::cerr << result.getError();
        return 1;
    }
    if (!paper) {
        for (const char* category : {"background", "label", "shape", "input-field"})
            std::cout << category << ' ' << config.listKeysForSpecialCategory(category).size() << '\n';
        return 0;
    }

    if (plane && (std::any_cast<INT>(config.getConfigValue("ipc")) != 1
                  || std::any_cast<INT>(config.getConfigValue("splash")) != 0))
        return 1;

    for (const auto& key : config.listKeysForSpecialCategory("wallpaper")) {
        std::filesystem::path asset(std::any_cast<STRING>(
            config.getSpecialConfigValue("wallpaper", "path", key.c_str())));
        const std::string mode = std::any_cast<STRING>(
            config.getSpecialConfigValue("wallpaper", "fit_mode", key.c_str()));
        const std::filesystem::path staged = std::filesystem::path(argv[2]).parent_path() / asset;
        const bool validPath = plane ? asset.is_absolute() : asset == asset.filename();
        if (!validPath || !std::filesystem::is_regular_file(staged)
            || (mode != "cover" && mode != "contain")) {
            std::cerr << "Fondo de staging ausente o inválido";
            return 1;
        }
        std::cout << key << ' ' << mode;
        if (plane)
            std::cout << ' ' << asset.string();
        std::cout << '\n';
    }
}
