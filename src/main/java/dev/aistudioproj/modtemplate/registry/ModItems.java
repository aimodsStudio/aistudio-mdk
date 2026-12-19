package dev.aistudioproj.modtemplate.registry;

import dev.aistudioproj.modtemplate.ModTemplate;
import net.minecraft.world.item.Item;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

/**
 * Реестр предметов. BlockItem'ы блоков добавляются сюда автоматически через ModBlocks.
 * Все предметы из этого реестра автоматически попадают во вкладку креатива мода (ModCreativeTabs).
 */
public final class ModItems {
    public static final DeferredRegister<Item> ITEMS =
            DeferredRegister.create(ForgeRegistries.ITEMS, ModTemplate.MODID);

    // Пример (раскомментировать и добавить в datagen/ModItemModelProvider + lang):
    // public static final RegistryObject<Item> EXAMPLE_ITEM = ITEMS.register("example_item",
    //         () -> new Item(new Item.Properties()));

    private ModItems() {
    }

    public static void register(IEventBus eventBus) {
        ITEMS.register(eventBus);
    }
}
