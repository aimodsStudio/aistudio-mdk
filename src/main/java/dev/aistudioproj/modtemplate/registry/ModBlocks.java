package dev.aistudioproj.modtemplate.registry;

import dev.aistudioproj.modtemplate.ModTemplate;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

import java.util.function.Supplier;

/**
 * Реестр блоков. Блоки, добавленные через registerBlock(), автоматически получают BlockItem
 * (он регистрируется в ModItems.ITEMS и попадает во вкладку креатива).
 */
public final class ModBlocks {
    public static final DeferredRegister<Block> BLOCKS =
            DeferredRegister.create(ForgeRegistries.BLOCKS, ModTemplate.MODID);

    // Пример (раскомментировать и добавить в datagen/ModBlockStateProvider, ModBlockLoot + lang):
    // (потребуются импорты net.minecraft.world.level.block.state.BlockBehaviour
    //  и net.minecraft.world.level.material.MapColor)
    // public static final RegistryObject<Block> EXAMPLE_BLOCK = registerBlock("example_block",
    //         () -> new Block(BlockBehaviour.Properties.of()
    //                 .mapColor(MapColor.STONE)
    //                 .strength(2.0F, 6.0F)
    //                 .requiresCorrectToolForDrops()));

    private ModBlocks() {
    }

    /** Регистрирует блок и сразу создаёт для него BlockItem. */
    @SuppressWarnings("unused")
    private static <T extends Block> RegistryObject<T> registerBlock(String name, Supplier<T> block) {
        RegistryObject<T> registered = BLOCKS.register(name, block);
        registerBlockItem(name, registered);
        return registered;
    }

    private static <T extends Block> void registerBlockItem(String name, RegistryObject<T> block) {
        ModItems.ITEMS.register(name, () -> new BlockItem(block.get(), new Item.Properties()));
    }

    public static void register(IEventBus eventBus) {
        BLOCKS.register(eventBus);
    }
}
