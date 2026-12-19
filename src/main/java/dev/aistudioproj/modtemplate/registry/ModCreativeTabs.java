package dev.aistudioproj.modtemplate.registry;

import dev.aistudioproj.modtemplate.ModTemplate;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.RegistryObject;

/**
 * Вкладки креатива мода.
 * Название вкладки берётся из lang-файлов по ключу "creativetab.<modid>.main".
 */
public final class ModCreativeTabs {
    public static final DeferredRegister<CreativeModeTab> CREATIVE_MODE_TABS =
            DeferredRegister.create(Registries.CREATIVE_MODE_TAB, ModTemplate.MODID);

    public static final RegistryObject<CreativeModeTab> MAIN_TAB = CREATIVE_MODE_TABS.register("main",
            () -> CreativeModeTab.builder()
                    .title(Component.translatable("creativetab." + ModTemplate.MODID + ".main"))
                    // TODO: заменить на собственный предмет, например ModItems.EXAMPLE_ITEM.get()
                    .icon(() -> new ItemStack(Items.BOOK))
                    .displayItems((parameters, output) ->
                            // Автоматически добавляем ВСЕ предметы мода (включая BlockItem'ы)
                            ModItems.ITEMS.getEntries().forEach(item -> output.accept(item.get())))
                    .build());

    private ModCreativeTabs() {
    }

    public static void register(IEventBus eventBus) {
        CREATIVE_MODE_TABS.register(eventBus);
    }
}
